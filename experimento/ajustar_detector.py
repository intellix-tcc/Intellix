"""Ajusta o detector de fora do escopo e grava backend/app/nlu/detector_escopo.json.

No experimento, os pesos foram gravados em 16/12/2026, antes da rotulação e do
congelamento do teste (17/12/2026). O programa só lê dados de desenvolvimento
(dados_dev.py) e é determinístico: rodar de novo, antes ou depois do
congelamento, grava os mesmos pesos.
"""
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "backend")]

import hashlib  # noqa: E402
import json  # noqa: E402

import numpy as np  # noqa: E402
from app.nlu.detector_escopo import ARQUIVO, DetectorForaEscopo  # noqa: E402
from dados_dev import RAIZ, carregar  # noqa: E402
from scipy.sparse import hstack  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402

CORTE = 0.5


def main():
    dados = carregar()
    X, y = [t for t, _, _ in dados], np.array([r for _, r, _ in dados])
    vs = [TfidfVectorizer(lowercase=True, strip_accents="unicode", sublinear_tf=True, **kw)
          for kw in (dict(ngram_range=(1, 2)), dict(analyzer="char_wb", ngram_range=(3, 5)))]
    M = hstack([v.fit_transform(X) for v in vs]).tocsr()
    clf = LogisticRegression(C=1.0, class_weight="balanced", max_iter=2000).fit(M, y)
    tabelas, i = [], 0
    for v in vs:
        nomes = v.get_feature_names_out()
        tabelas.append({n: [round(float(v.idf_[k]), 8), round(float(clf.coef_[0][i + k]), 8)]
                        for k, n in enumerate(nomes)})
        i += len(nomes)
    digest = hashlib.sha256(json.dumps(dados, ensure_ascii=False).encode()).hexdigest()
    pacote = {"corte": CORTE, "vies": float(clf.intercept_[0]), "palavras": tabelas[0], "trechos": tabelas[1],
              "metadados": {"perguntas": len(y), "fora_do_escopo": int(y.sum()), "sha256_dados": digest,
                            "modelo": "TF-IDF (palavras 1-2, caracteres 3-5) + regressao logistica C=1, balanceada"}}
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(pacote, f, ensure_ascii=False, separators=(",", ":"))
    d = DetectorForaEscopo.carregar()
    dif = max(abs(d.probabilidade(t) - p) for t, p in zip(X, clf.predict_proba(M)[:, 1]))
    assert dif < 1e-5, f"a conta em Python puro diverge do scikit-learn: {dif}"
    print(f"{ARQUIVO.relative_to(RAIZ)}: {len(y)} perguntas, {y.sum()} fora do escopo; "
          f"dados {digest[:12]}; divergência máxima {dif:.1e}")


if __name__ == "__main__":
    main()
