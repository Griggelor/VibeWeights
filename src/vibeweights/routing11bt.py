"""Optional AY open-set veto for a single BQ receiver. Does not alter VWP2."""
from hashlib import sha256
import numpy as np

if __package__:
    from .population11bn import Population
else:
    from population11bn import Population

MODES = ("bias", "diagonal", "full")
SIZES = {"bias": 0, "diagonal": 120, "full": 60 + 1830}
TRIANGLE = np.tril_indices(60)


def _distance(values, params):
    centered = values.astype(float) - params[:60]
    if len(params) == 120:
        transformed = centered * params[60:]
    else:
        factor = np.zeros((60, 60))
        factor[TRIANGLE] = params[60:]
        transformed = np.einsum("ij,kj->ik", centered, factor, optimize=False)
    return np.einsum("ij,ij->i", transformed, transformed)


def _margin(x, gate):
    return np.einsum("ij,j->i", x.astype(float), gate[:-1]) + gate[-1]


def fit(mode, training, calibration, gate, *, shrink=False):
    """Learn a veto only from the same target features used by the BO gate."""
    if (type(shrink) is not bool or mode not in MODES or training.shape != (160, 480) or calibration.shape != (40, 480)
            or gate.shape != (481,) or any(x.dtype.kind not in "iuf" or not np.isfinite(x).all()
                                          for x in (training, calibration, gate))):
        raise ValueError("invalid calibration material")
    if len(np.unique(np.vstack((training, calibration)), axis=0)) != 200:
        raise ValueError("repeated observations")
    with np.errstate(over="raise", invalid="raise", divide="raise"):
        margins = _margin(calibration, gate)
        use = margins > 0
        if not np.any(use):
            raise ValueError("no positive calibration cases")
        if mode == "bias":
            params = np.empty(0, "<f2")
            threshold = np.quantile(margins[use], .10)
        else:
            features = training[:, -60:].astype(float)
            center = features.mean(axis=0)
            covariance = np.cov(features, rowvar=False)
            ridge = .05 * np.trace(covariance) / 60
            if not np.isfinite(ridge) or ridge <= 0:
                raise ValueError("no variation in target features")
            if mode == "full" and shrink:
                # BU: shrink correlations toward zero, preserve marginal variances.
                covariance = .5 * (covariance + np.diag(np.diag(covariance)))
            covariance += np.eye(60) * ridge
            if mode == "diagonal":
                scale = 1 / np.sqrt(np.diag(covariance))
            else:
                scale = np.linalg.solve(np.linalg.cholesky(covariance), np.eye(60))[TRIANGLE]
            params = np.r_[center, scale].astype("<f2")
            distances = _distance(calibration[use, -60:], params.astype(float))
            threshold = np.quantile(distances, .90)
        return params.tobytes() + np.asarray(threshold, "<f4").tobytes()


def bind(mode, record, payload):
    """Bind the auxiliary decision to the exact receiver revision."""
    if mode not in MODES or type(record) is not bytes or type(payload) is not bytes:
        raise ValueError("invalid detector")
    body = b"VWT1" + bytes([MODES.index(mode)]) + payload
    return body + sha256(record + body).digest()


class Router:
    def __init__(self, record, detector=None):
        self.pop = Population.decode(record)
        self.mode = None
        if detector is None:
            return
        if (type(detector) is not bytes or len(detector) < 41 or detector[:4] != b"VWT1"
                or detector[4] >= len(MODES) or len(self.pop.keys) != 1
                or sha256(record + detector[:-32]).digest() != detector[-32:]):
            raise ValueError("unbound routing decision")
        self.mode = MODES[detector[4]]
        if len(detector) != 41 + 2*SIZES[self.mode]:
            raise ValueError("incorrect detector size")
        self.params = np.frombuffer(detector[5:-36], "<f2").astype(float)
        self.threshold = float(np.frombuffer(detector[-36:-32], "<f4")[0])
        scales = self.params[60:]
        if self.mode == "full":
            scales = scales[TRIANGLE[0] == TRIANGLE[1]]
        if (not np.isfinite(self.params).all() or not np.isfinite(self.threshold)
                or self.threshold < 0 or np.any(scales <= 0)):
            raise ValueError("invalid routing parameters")
        self.gate = self.pop._heads[self.pop.keys[0]].gate

    def predict(self, x):
        """Return probabilities and the final routing mask. No exam metadata."""
        scores, owners = self.pop.predict(x)
        active = np.array([key is not None for key in owners], dtype=bool)
        if self.mode is None:
            return scores, active
        with np.errstate(over="raise", invalid="raise"):
            if self.mode == "bias":
                veto = _margin(x, self.gate) <= self.threshold
            else:
                veto = _distance(x[:, -60:], self.params) > self.threshold
            blocked = active & veto
            if blocked.any():
                # Preserve the frozen reference's batch shape and rounding.
                scores[blocked] = self.pop.base.scores(x)[blocked]
            return scores, active & ~veto
