import { useEffect, useMemo, useState } from "react";
import Icone from "../componentes/Icone";
import { buscarExtratoFiado, buscarFiado } from "../servicos/api";
import { datasetAtivo } from "../utils/dataset";

// Fiado / contas a receber (GET /fiado, backend/app/fiado.py).
//
// Nos testes com gestores de pequenos negócios, o "fiado" é a anotação mais
// comum depois da venda: quem levou, quanto falta e desde quando. Esta tela é
// a caderneta digital: o total a receber, a idade das dívidas (os pagamentos
// abatem a compra mais antiga primeiro) e, por cliente, o extrato de compras
// fiadas e pagamentos. O cálculo é todo do backend; aqui só se mostra.

const moeda = (v) => Number(v || 0).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

// "2026-10-05" -> "05/10/2026", sem passar por Date (evita o deslocamento de fuso).
function dataBr(iso) {
  if (!iso) return "—";
  const [a, m, d] = String(iso).split("-");
  return `${d}/${m}/${a}`;
}

// Cor por faixa de atraso: quanto mais velha a dívida, mais quente.
const TOM_FAIXA = {
  "até 30 dias": "ok",
  "31 a 60 dias": "atencao",
  "61 a 90 dias": "alerta",
  "mais de 90 dias": "critico",
};

function normalizar(t) {
  return String(t || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/\p{M}/gu, "");
}

export default function Fiado({ onPerguntar, onIrParaImportar }) {
  const [dados, setDados] = useState(null);
  const [erro, setErro] = useState(null);
  const [carregando, setCarregando] = useState(true);
  const [tentativa, setTentativa] = useState(0);
  const [busca, setBusca] = useState("");
  const [aberto, setAberto] = useState(null); // cliente com a caderneta aberta
  const dataset = datasetAtivo();

  useEffect(() => {
    let ativo = true;
    buscarFiado()
      .then((d) => {
        if (!ativo) return;
        setDados(d);
        setErro(null);
      })
      .catch((e) => ativo && setErro(e))
      .finally(() => ativo && setCarregando(false));
    return () => {
      ativo = false;
    };
  }, [tentativa]);

  const devedores = useMemo(() => {
    const lista = dados?.devedores || [];
    const alvo = normalizar(busca.trim());
    return alvo ? lista.filter((d) => normalizar(d.cliente).includes(alvo)) : lista;
  }, [dados, busca]);

  const r = dados?.resumo;
  const semFiado = dados && !dados.devedores.length && !dados.quitados.length && !dados.pagamentos_sem_fiado.length;

  return (
    <div className="pagina fiado">
      <header className="pagina-cabecalho anima-entrada">
        <p className="eyebrow">◆ Contas a receber</p>
        <h1 className="pagina-titulo">Fiado</h1>
        <p className="pagina-sub">
          Quem levou a prazo, quanto ainda falta receber e há quanto tempo. Os pagamentos abatem a compra
          fiada mais antiga primeiro, como num caderno.
        </p>
        <p className="painel-status fiado-status">
          <Icone nome="planilha" size={13} />
          {dataset ? dataset.rotulo : "Base de demonstração"}
          {dados && ` · posição em ${dataBr(dados.referencia)}`}
        </p>
      </header>

      {carregando && <p className="fiado-carregando">Calculando o fiado…</p>}

      {erro && (
        <div className="fiado-erro" role="alert">
          <Icone nome="alerta" size={16} />
          <span>{erro.mensagem || "Não consegui carregar o fiado agora."}</span>
          <button
            type="button"
            className="painel-botao-secundario"
            onClick={() => {
              setCarregando(true);
              setTentativa((t) => t + 1);
            }}
          >
            Tentar de novo
          </button>
        </div>
      )}

      {semFiado && <SemFiado onIrParaImportar={onIrParaImportar} />}

      {r && !semFiado && (
        <>
          <section className="fiado-kpis anima-entrada" aria-label="Resumo do fiado">
            <Kpi rotulo="A receber" valor={moeda(r.a_receber)} destaque />
            <Kpi
              rotulo="Clientes devendo"
              valor={r.clientes_devendo.toLocaleString("pt-BR")}
              detalhe={r.maior_devedor ? `maior saldo: ${r.maior_devedor}` : null}
            />
            <Kpi
              rotulo="Dívida mais antiga"
              valor={`${r.mais_antigo_dias} ${r.mais_antigo_dias === 1 ? "dia" : "dias"}`}
              detalhe="desde a compra ainda não paga"
            />
            <Kpi
              rotulo="Já recebido de fiado"
              valor={moeda(r.recebido)}
              detalhe={`de ${moeda(r.vendido_a_prazo)} vendidos a prazo`}
            />
          </section>

          <Faixas porFaixa={r.por_faixa} total={r.a_receber} />

          <section className="fiado-secao" aria-labelledby="h-devedores">
            <div className="fiado-secao-topo">
              <h2 id="h-devedores">Quem está devendo</h2>
              <div className="fiado-acoes">
                <label className="fiado-busca">
                  <Icone nome="lupa" size={15} />
                  <span className="sr-only">Buscar cliente</span>
                  <input
                    type="search"
                    placeholder="Buscar cliente"
                    value={busca}
                    onChange={(e) => setBusca(e.target.value)}
                  />
                </label>
                {onPerguntar && (
                  <button
                    type="button"
                    className="painel-botao-secundario"
                    onClick={() => onPerguntar("Quem está me devendo?")}
                  >
                    <Icone nome="perguntar" size={15} />
                    Perguntar no chat
                  </button>
                )}
              </div>
            </div>

            {devedores.length === 0 ? (
              <p className="fiado-vazio-lista">
                {busca ? `Nenhum devedor com "${busca}".` : "Ninguém devendo. Todo o fiado foi pago."}
              </p>
            ) : (
              <div className="fiado-tabela-rolagem">
                <table className="fiado-tabela">
                  <thead>
                    <tr>
                      <th scope="col">Cliente</th>
                      <th scope="col" className="num">Saldo</th>
                      <th scope="col" className="num">Levou fiado</th>
                      <th scope="col" className="num">Já pagou</th>
                      <th scope="col">Em aberto desde</th>
                      <th scope="col">Último pagamento</th>
                      <th scope="col"><span className="sr-only">Caderneta</span></th>
                    </tr>
                  </thead>
                  <tbody>
                    {devedores.map((d) => (
                      <LinhaDevedor
                        key={d.cliente}
                        devedor={d}
                        aberto={aberto === d.cliente}
                        onAlternar={() => setAberto(aberto === d.cliente ? null : d.cliente)}
                      />
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>

          {dados.pagamentos_sem_fiado.length > 0 && (
            <details className="fiado-secao fiado-detalhes">
              <summary>
                <Icone nome="alerta" size={15} />
                {dados.pagamentos_sem_fiado.length}{" "}
                {dados.pagamentos_sem_fiado.length === 1 ? "cliente pagou" : "clientes pagaram"} sem fiado
                registrado na planilha ({moeda(r.pago_sem_fiado_registrado)})
              </summary>
              <p className="fiado-explica">
                Esses pagamentos são, quase sempre, de fiado anterior ao período da planilha. Eles não contam
                como venda nem viram crédito do cliente. Para o saldo ficar completo, importe também os meses
                anteriores.
              </p>
              <ul className="fiado-lista-simples">
                {dados.pagamentos_sem_fiado.map((p) => (
                  <li key={p.cliente}>
                    <span>{p.cliente}</span>
                    <span className="num">{moeda(p.pago_sem_fiado_registrado)}</span>
                    <span className="fiado-data">último em {dataBr(p.ultimo_pagamento)}</span>
                  </li>
                ))}
              </ul>
            </details>
          )}

          {dados.quitados.length > 0 && (
            <details className="fiado-secao fiado-detalhes">
              <summary>
                <Icone nome="check" size={15} />
                {dados.quitados.length} {dados.quitados.length === 1 ? "cliente quitou" : "clientes quitaram"} o
                fiado
              </summary>
              <ul className="fiado-lista-simples">
                {dados.quitados.map((q) => (
                  <li key={q.cliente}>
                    <span>{q.cliente}</span>
                    <span className="num">{moeda(q.comprado_a_prazo)}</span>
                    <span className="fiado-data">quitado em {dataBr(q.ultimo_pagamento)}</span>
                  </li>
                ))}
              </ul>
            </details>
          )}
        </>
      )}
    </div>
  );
}

function Kpi({ rotulo, valor, detalhe, destaque = false }) {
  return (
    <div className={`fiado-kpi${destaque ? " destaque" : ""}`}>
      <p className="fiado-kpi-rotulo">{rotulo}</p>
      <p className="fiado-kpi-valor">{valor}</p>
      {detalhe && <p className="fiado-kpi-detalhe">{detalhe}</p>}
    </div>
  );
}

// Idade das dívidas: uma barra empilhada por faixa de atraso, com legenda.
function Faixas({ porFaixa, total }) {
  if (!total) return null;
  const descricao = porFaixa
    .filter((f) => f.valor > 0)
    .map((f) => `${f.faixa}: ${moeda(f.valor)}`)
    .join("; ");
  return (
    <section className="fiado-secao" aria-labelledby="h-faixas">
      <h2 id="h-faixas">Há quanto tempo está em aberto</h2>
      <div className="fiado-faixas-barra" role="img" aria-label={`Fiado por tempo em aberto. ${descricao}.`}>
        {porFaixa
          .filter((f) => f.valor > 0)
          .map((f) => (
            <span
              key={f.faixa}
              className={`fiado-faixa tom-${TOM_FAIXA[f.faixa]}`}
              style={{ width: `${(f.valor / total) * 100}%` }}
            />
          ))}
      </div>
      <ul className="fiado-faixas-legenda">
        {porFaixa.map((f) => (
          <li key={f.faixa} className={f.valor ? "" : "apagada"}>
            <span className={`fiado-ponto tom-${TOM_FAIXA[f.faixa]}`} aria-hidden="true" />
            <span className="fiado-faixa-nome">{f.faixa}</span>
            <strong>{moeda(f.valor)}</strong>
            <span className="fiado-faixa-qtd">
              {f.clientes} {f.clientes === 1 ? "cliente" : "clientes"}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function LinhaDevedor({ devedor: d, aberto, onAlternar }) {
  return (
    <>
      <tr className={aberto ? "aberta" : ""}>
        <th scope="row">{d.cliente}</th>
        <td className="num forte">{moeda(d.saldo)}</td>
        <td className="num">{moeda(d.comprado_a_prazo)}</td>
        <td className="num">{moeda(d.pago)}</td>
        <td>
          {dataBr(d.em_aberto_desde)}{" "}
          <span className={`fiado-selo tom-${TOM_FAIXA[d.faixa]}`}>
            {d.dias_em_aberto} {d.dias_em_aberto === 1 ? "dia" : "dias"}
          </span>
        </td>
        <td>{d.ultimo_pagamento ? dataBr(d.ultimo_pagamento) : <span className="fiado-nunca">nunca pagou</span>}</td>
        <td>
          <button type="button" className="fiado-botao-extrato" aria-expanded={aberto} onClick={onAlternar}>
            {aberto ? "Fechar" : "Caderneta"}
          </button>
        </td>
      </tr>
      {aberto && (
        <tr className="fiado-extrato-linha">
          <td colSpan={7}>
            <Extrato cliente={d.cliente} />
          </td>
        </tr>
      )}
    </>
  );
}

function Extrato({ cliente }) {
  const [extrato, setExtrato] = useState(null);
  const [erro, setErro] = useState(null);

  useEffect(() => {
    let ativo = true;
    buscarExtratoFiado(cliente)
      .then((e) => ativo && setExtrato(e))
      .catch((e) => ativo && setErro(e));
    return () => {
      ativo = false;
    };
  }, [cliente]);

  if (erro) return <p className="fiado-erro-inline">{erro.mensagem || "Não consegui abrir a caderneta."}</p>;
  if (!extrato) return <p className="fiado-carregando">Abrindo a caderneta…</p>;

  return (
    <table className="fiado-extrato" aria-label={`Caderneta de ${cliente}`}>
      <thead>
        <tr>
          <th scope="col">Data</th>
          <th scope="col">Lançamento</th>
          <th scope="col" className="num">Valor</th>
          <th scope="col" className="num">Saldo</th>
        </tr>
      </thead>
      <tbody>
        {extrato.movimentos.map((m, i) => (
          <tr key={i} className={m.tipo}>
            <td>{dataBr(m.data)}</td>
            <td>
              {m.tipo === "compra" ? (
                <>Levou {m.descricao}</>
              ) : (
                <>Pagou{m.forma_pagamento ? ` (${m.forma_pagamento})` : ""}</>
              )}
            </td>
            <td className="num">
              {m.tipo === "compra" ? "+" : "−"} {moeda(m.valor)}
            </td>
            <td className="num forte">{moeda(m.saldo)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function SemFiado({ onIrParaImportar }) {
  return (
    <section className="fiado-secao fiado-vazio anima-entrada">
      <Icone nome="cartao" size={28} />
      <h2>Nenhuma venda fiada nesta base</h2>
      <p>
        Para acompanhar o fiado, importe uma planilha em que as vendas a prazo tenham a forma de pagamento
        <strong> &quot;A prazo&quot;</strong> ou <strong>&quot;Fiado&quot;</strong> e os pagamentos apareçam como
        linhas com o cliente, a data e o valor pago, sem produto. Se preferir, use uma coluna{" "}
        <strong>&quot;tipo&quot;</strong> com &quot;venda&quot; ou &quot;pagamento&quot;.
      </p>
      {onIrParaImportar && (
        <button type="button" className="painel-botao-secundario" onClick={onIrParaImportar}>
          <Icone nome="importar" size={15} />
          Importar planilha
        </button>
      )}
    </section>
  );
}
