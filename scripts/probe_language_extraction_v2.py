"""Fresh held dialogue cohort for the v2 extraction transport. No dev246 reuse."""
from probe_real_language_baselines import main

CASES = (
 {"name":"english-fresh","premises":[("Operation 8 is scheduled ahead of operation 34.",[8,34]),
    ("Only after operation 34 may operation 52 begin.",[34,52])],
  "question":"Is operation 8 earlier than operation 52?","query":[8,52],
  "recall":"Does operation 52 take place after operation 8?",
  "correction":"Correction: operation 59, rather than operation 52, comes after operation 34.",
  "new_edge":[34,59],"new_query":[8,59],"new_question":"Does operation 8 precede operation 59?"},
 {"name":"german-fresh","premises":[("Vorgang 6 findet vor Vorgang 27 statt.",[6,27]),
    ("Vorgang 43 beginnt erst nach Vorgang 27.",[27,43])],
  "question":"Liegt Vorgang 6 zeitlich vor Vorgang 43?","query":[6,43],
  "recall":"Findet Vorgang 43 nach Vorgang 6 statt?",
  "correction":"Berichtigung: Statt Vorgang 43 folgt Vorgang 61 auf Vorgang 27.",
  "new_edge":[27,61],"new_query":[6,61],"new_question":"Geht Vorgang 6 dem Vorgang 61 voraus?"},
 {"name":"english-reversed","premises":[("Stage 32 takes place after stage 19.",[19,32]),
    ("Stage 32 comes before stage 47.",[32,47])],
  "question":"Does stage 47 occur after stage 19?","query":[19,47],
  "recall":"Is stage 19 ahead of stage 47?",
  "correction":"Correction: stage 54 follows stage 32 instead of stage 47.",
  "new_edge":[32,54],"new_query":[19,54],"new_question":"Is stage 54 later than stage 19?"},
)
NEGATIVES=("The labels 16 and 38 are printed in blue.", "Die Kisten 20 und 49 wiegen gleich viel.",
           "Item 18 may occur before or after item 44; neither order is required.")

if __name__=="__main__":
    main(cases=CASES,negatives=NEGATIVES,contract="dev250-extraction-v2-fresh-dialogue")
