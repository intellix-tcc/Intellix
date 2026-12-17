"""Compara desenhos de detector de fora do escopo por validação cruzada.

Só usa dados de desenvolvimento (dados_dev.py). Corte fixo de 0,5 e pesos
balanceados, decididos antes de olhar os resultados, para não multiplicar
graus de liberdade com uma amostra pequena.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "backend")]

import numpy as np  # noqa: E402
import torch  # noqa: E402
from app.nlu.modelo_nlu import ModeloIntellix, tokenizar  # noqa: E402
from dados_dev import RAIZ, carregar  # noqa: E402
from scipy.sparse import csr_matrix, hstack  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import precision_recall_fscore_support  # noqa: E402
from sklearn.model_selection import RepeatedStratifiedKFold  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402

PESOS = RAIZ / "ia training" / "modelos" / "intellix_nlu_v1.2.1_2026-12-03_sem_sobreposicao.pt"


def vetores_rede(textos):
    m = ModeloIntellix(str(PESOS))
    guardado = {}
    camadas = [c for c in m.modelo.modules() if isinstance(c, torch.nn.LSTM)]
    camadas[0].register_forward_hook(lambda _m, _e, s: guardado.update(h=s[0]))
    out = []
    for t in textos:
        x = torch.tensor([[m.vocab.get(k, m.vocab["<UNK>"]) for k in tokenizar(t)]])
        with torch.no_grad():
            li, _ = m.modelo(x)
        out.append(np.concatenate([guardado["h"][0].mean(0).numpy(), torch.softmax(li, 1)[0].numpy()]))
    return np.array(out)


def main():
    dados = carregar()
    X = np.array([t for t, _, _ in dados], dtype=object)
    y = np.array([r for _, r, _ in dados])
    ext = np.array([o == "externas_148" for _, _, o in dados])
    rede = vetores_rede(X)

    def feats(nome, tr, te):
        a, b = [], []
        if "texto" in nome:
            for kw in (dict(ngram_range=(1, 2)), dict(analyzer="char_wb", ngram_range=(3, 5))):
                v = TfidfVectorizer(lowercase=True, strip_accents="unicode", sublinear_tf=True, **kw)
                a.append(v.fit_transform(X[tr]))
                b.append(v.transform(X[te]))
        if "rede" in nome:
            s = StandardScaler().fit(rede[tr])
            a.append(csr_matrix(s.transform(rede[tr]) / 16))
            b.append(csr_matrix(s.transform(rede[te]) / 16))
        return hstack(a).tocsr(), hstack(b).tocsr()

    print(f"desenvolvimento: {len(y)} perguntas, {y.sum()} fora do escopo\n")
    print(f"{'desenho':14s} {'precisao':>8s} {'recall':>7s} {'F1':>6s} {'recusa indevida':>16s}   (só nas 148 externas)")
    for nome in ("texto", "rede", "texto+rede"):
        linhas = []
        for rep in range(10):
            pred = np.zeros(len(y))
            for tr, te in RepeatedStratifiedKFold(n_splits=10, n_repeats=1, random_state=rep).split(X, y):
                a, b = feats(nome, tr, te)
                c = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000).fit(a, y[tr])
                pred[te] = c.predict_proba(b)[:, 1] >= 0.5
            p, r, f, _ = precision_recall_fscore_support(y[ext], pred[ext], average="binary")
            linhas.append((p, r, f, pred[ext][y[ext] == 0].mean()))
        m = np.mean(linhas, 0)
        print(f"{nome:14s} {m[0]:8.3f} {m[1]:7.3f} {m[2]:6.3f} {m[3]:16.3f}")


if __name__ == "__main__":
    main()
