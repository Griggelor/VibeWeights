"""Scoped process/allocator telemetry for the exclusive diagnostic process.

Not physical GPU residency, a hard memory cap or driver peak measurement.
CPU working set/RSS and CUDA allocator bytes are separate, never added.
"""
import platform
from time import perf_counter
from pathlib import Path
import torch
from .abi import ContractError
from .execution_device import resolve_device

def host_memory():
    system=platform.system()
    if system=="Windows":
        import ctypes as c
        from ctypes import wintypes as w
        class PMC(c.Structure):
            _fields_=[("cb",w.DWORD),("PageFaultCount",w.DWORD)]+[(k,c.c_size_t) for k in (
                "PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage",
                "QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage","PrivateUsage")]
        class MS(c.Structure):
            _fields_=[("dwLength",w.DWORD),("dwMemoryLoad",w.DWORD)]+[(k,c.c_ulonglong) for k in (
                "ullTotalPhys","ullAvailPhys","ullTotalPageFile","ullAvailPageFile","ullTotalVirtual","ullAvailVirtual","ullAvailExtendedVirtual")]
        kernel=c.WinDLL("kernel32",use_last_error=True)
        psapi=c.WinDLL("psapi",use_last_error=True)
        kernel.GetCurrentProcess.argtypes=[];kernel.GetCurrentProcess.restype=w.HANDLE
        psapi.GetProcessMemoryInfo.argtypes=[w.HANDLE,c.POINTER(PMC),w.DWORD]
        psapi.GetProcessMemoryInfo.restype=w.BOOL
        kernel.GlobalMemoryStatusEx.argtypes=[c.POINTER(MS)];kernel.GlobalMemoryStatusEx.restype=w.BOOL
        proc=PMC();proc.cb=c.sizeof(proc);mem=MS();mem.dwLength=c.sizeof(mem)
        if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),c.byref(proc),proc.cb):
            raise OSError(c.get_last_error(),"GetProcessMemoryInfo")
        if not kernel.GlobalMemoryStatusEx(c.byref(mem)):raise OSError(c.get_last_error(),"GlobalMemoryStatusEx")
        return {"source":"Windows working set / GlobalMemoryStatusEx","process_resident_bytes":int(proc.WorkingSetSize),
            "process_lifetime_peak_resident_bytes":int(proc.PeakWorkingSetSize),"system_total_bytes":int(mem.ullTotalPhys),
            "system_available_bytes":int(mem.ullAvailPhys)}
    if system=="Linux":
        def read(path,keys):
            out={}
            for line in Path(path).read_text(encoding="ascii").splitlines():
                key,sep,value=line.partition(":")
                if key in keys:
                    parts=value.split()
                    if len(parts)!=2 or parts[1]!="kB":raise ContractError("host memory unit")
                    out[key]=int(parts[0])*1024
            if set(out)!=set(keys):raise ContractError("host memory fields")
            return out
        p=read("/proc/self/status",["VmRSS","VmHWM"]);m=read("/proc/meminfo",["MemTotal","MemAvailable"])
        return {"source":"Linux procfs RSS / MemAvailable","process_resident_bytes":p["VmRSS"],
            "process_lifetime_peak_resident_bytes":p["VmHWM"],"system_total_bytes":m["MemTotal"],"system_available_bytes":m["MemAvailable"]}
    return {"source":"unsupported","process_resident_bytes":None,"process_lifetime_peak_resident_bytes":None,
            "system_total_bytes":None,"system_available_bytes":None}

def allocator_memory(device):
    if device.type=="cpu":return None
    torch.cuda.synchronize(device)
    free,total=torch.cuda.mem_get_info(device)
    return {"allocated_bytes":int(torch.cuda.memory_allocated(device)),
            "reserved_bytes":int(torch.cuda.memory_reserved(device)),
            "peak_allocated_bytes":int(torch.cuda.max_memory_allocated(device)),
            "peak_reserved_bytes":int(torch.cuda.max_memory_reserved(device)),
            "backend_reported_free_bytes":int(free),"backend_reported_total_bytes":int(total)}

class ScopedMemory:
    """Sequential exclusive diagnostic process. Reset allocator peaks per phase."""
    def __init__(self,device):
        self.device=resolve_device(device);self.phases=[];self._active=False

    def measure(self,name,fn):
        if self._active or not isinstance(name,str) or not name or any(r["name"]==name for r in self.phases):
            raise ContractError("memory telemetry phase")
        self._active=True
        try:
            if self.device.type=="cuda":
                torch.cuda.synchronize(self.device)
                torch.cuda.reset_peak_memory_stats(self.device)
            before_host=host_memory();before=allocator_memory(self.device);start=perf_counter()
            result=fn()
            after=allocator_memory(self.device);elapsed=perf_counter()-start;after_host=host_memory()
            row={"name":name,"elapsed_seconds":elapsed,"host_before":before_host,"host_after":after_host,
                 "allocator_before":before,"allocator_after":after}
            if after is not None:
                for kind in ("allocated","reserved"):
                    peak=after["peak_"+kind+"_bytes"];baseline=before[kind+"_bytes"]
                    if peak<max(baseline,after[kind+"_bytes"]):raise ContractError("allocator peak accounting")
                    row["peak_additional_"+kind+"_bytes"]=peak-baseline
                row["min_boundary_backend_free_bytes"]=min(before["backend_reported_free_bytes"],after["backend_reported_free_bytes"])
            self.phases.append(row)
            return result
        finally:self._active=False

    def report(self):
        return {"contract":"scoped-native-memory-v1","device":str(self.device),
                "phases":list(self.phases),"scope":"exclusive diagnostic process; host boundary RSS/working set and lifetime high-water mark; GPU scoped PyTorch allocator peaks; backend free sampled at boundaries, not physical UMA or minimum transient free"}
