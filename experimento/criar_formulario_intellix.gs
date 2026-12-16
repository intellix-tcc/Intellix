/**
 * Cria o formulário de coleta do TC Intellix na sua conta Google.
 *
 * Como usar (no computador):
 *   1. Troque o e-mail em CONTATO, logo abaixo.
 *   2. Abra script.google.com > Novo projeto e cole este arquivo inteiro.
 *   3. Clique em Executar e autorize.
 *   4. O link para divulgar aparece em "Registro de execução".
 */
var CONTATO = 'COLOQUE_AQUI_O_EMAIL_DO_GRUPO';

var TCE =
  'TERMO DE CONSENTIMENTO ESCLARECIDO\n\n' +
  'Você está sendo convidado(a) a participar de uma pesquisa do Trabalho de Curso em Ciência da ' +
  'Computação da Universidade Paulista (UNIP), realizada por Amanda Eleoterio Silva, Erik Alves ' +
  'Gonçalves, Ilana dos Santos Caetano da Silva e Maria Luiza dos Anjos Santos, sob orientação da ' +
  'Prof.ª Stephany Mendes Oliveira.\n\n' +
  'OBJETIVO: avaliar como um programa de computador interpreta perguntas sobre vendas escritas ' +
  'livremente em português. Quem está sendo avaliado é o programa, não você.\n\n' +
  'O QUE VOCÊ VAI FAZER: escrever 10 perguntas curtas sobre uma loja fictícia. Leva cerca de 8 ' +
  'minutos. Não existe resposta certa ou errada.\n\n' +
  'SEUS DADOS: não pedimos nome, e-mail, telefone nem documento. Ficam registrados apenas as ' +
  'perguntas que você escrever, o quadrimestre do seu aniversário (usado só para sortear o grupo de ' +
  'perguntas) e a data e a hora do envio. Cada participante recebe um código, como P01. Por favor, ' +
  'não escreva dados pessoais nem informações de empresas reais.\n\n' +
  'USO: as perguntas, sem identificação, serão usadas para testar o programa e poderão ser ' +
  'publicadas no trabalho e em seu repositório público, para que a banca confira os resultados.\n\n' +
  'PARTICIPAÇÃO VOLUNTÁRIA: não há pagamento nem prejuízo se você não quiser participar. Você pode ' +
  'desistir a qualquer momento, fechando a página antes de enviar. Depois do envio, como a resposta ' +
  'é anônima, não será possível localizá-la para excluir.\n\n' +
  'DÚVIDAS: ' + CONTATO;

var LOJA =
  'Imagine que você é dono(a) desta loja e tem um assistente que consulta o registro de vendas. ' +
  'Escreva as perguntas para ele como escreveria em uma conversa de celular.\n\n' +
  'A LOJA: vende roupas, calçados, acessórios, eletrônicos, itens para casa, beleza, alimentos e ' +
  'bebidas. Tem registros de vendas de janeiro de 2023 até hoje.\n\n' +
  'ALGUNS PRODUTOS: Tênis casual, Calça jeans, Bota couro, Smartwatch, Fone bluetooth, Perfume ' +
  'importado, Vinho tinto, Cesta de café.\n\n' +
  'EQUIPE DE VENDAS: Amanda, Carlos, Fernanda, Rodrigo, Patrícia e Gustavo.';

// Cada situação cobre uma das 12 intenções. O código entre colchetes não aparece
// para o participante: serve só para quem lê este script.
var GRUPOS = [
  { nome: 'Janeiro a abril', situacoes: [
    /* [total_vendas_periodo] */ 'Você está fechando as contas de uma época à sua escolha e quer saber o dinheiro que a loja fez nela.',
    /* [top_clientes]         */ 'Você quer mandar um presente de agradecimento para as pessoas que mais deixaram dinheiro na loja.',
    /* [vendas_por_pagamento] */ 'Você quer entender de que jeito as pessoas acertam a conta na hora da compra.',
    /* [variacao_periodo]     */ 'Você quer saber se o negócio melhorou ou piorou de um tempo para cá, e em que proporção.'
  ]},
  { nome: 'Maio a agosto', situacoes: [
    /* [top_produtos]         */ 'Você vai repor as prateleiras e quer descobrir o que as pessoas mais levam.',
    /* [ticket_medio]         */ 'Você quer saber quanto, em geral, uma pessoa deixa na loja a cada vez que compra.',
    /* [vendas_por_canal]     */ 'A loja atende no balcão, pela internet e por mensagem. Você quer saber o peso de cada um no resultado.',
    /* [comparacao_periodos]  */ 'Você quer colocar lado a lado dois momentos da loja, à sua escolha, e ver em qual deles foi melhor.'
  ]},
  { nome: 'Setembro a dezembro', situacoes: [
    /* [produtos_sem_saida]   */ 'Você desconfia que há mercadoria que ninguém levou em certa época e quer descobrir quais são.',
    /* [quantidade_vendas]    */ 'Você não quer saber de valores: quer saber o número de vezes que alguém fechou uma compra.',
    /* [desempenho_vendedor]  */ 'Você vai conversar com alguém da equipe e quer saber os resultados dessa pessoa. Escolha um nome: Amanda, Carlos, Fernanda, Rodrigo, Patrícia ou Gustavo.',
    /* [vendas_por_categoria] */ 'Você quer saber como o resultado se divide entre roupas, calçados, bebidas, eletrônicos e assim por diante.'
  ]}
];

function criarFormulario() {
  if (CONTATO.indexOf('@') < 0) {
    throw new Error('Antes de executar, troque o e-mail em CONTATO, no começo do script.');
  }

  var form = FormApp.create('Pesquisa: perguntas sobre as vendas de uma loja (8 min)');
  form.setTitle('Pesquisa: perguntas sobre as vendas de uma loja');
  form.setDescription(TCE);
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('Obrigado! Sua resposta foi registrada.');

  // Página 1: termo de consentimento
  var aceite = form.addMultipleChoiceItem();
  aceite.setTitle('Você tem 18 anos ou mais, leu o termo acima e aceita participar?').setRequired(true);

  // Página 2: perguntas livres (amostra natural), antes de qualquer situação dirigida
  var pLivres = form.addPageBreakItem().setTitle('Suas perguntas').setHelpText(LOJA);
  for (var i = 1; i <= 3; i++) {
    pergunta(form, 'Pergunta livre ' + i,
      'O que você gostaria de saber sobre as vendas da sua loja? Escreva uma pergunta só.');
  }
  pergunta(form, 'Pergunta com pressa',
    'Escreva uma pergunta do jeito que digitaria com muita pressa, com o mínimo de palavras.');

  aceite.setChoices([
    aceite.createChoice('Sim, aceito participar', pLivres),
    aceite.createChoice('Não aceito', FormApp.PageNavigationType.SUBMIT)
  ]);

  // Página 3: produto, pedido fora do registro e sorteio do grupo
  form.addPageBreakItem().setTitle('Mais duas perguntas');
  pergunta(form, 'Pergunta sobre um produto',
    'Escolha um produto da loja (por exemplo: Tênis casual, Calça jeans, Bota couro, Smartwatch, Fone ' +
    'bluetooth, Perfume importado, Vinho tinto ou Cesta de café) e pergunte algo sobre as vendas dele.');
  pergunta(form, 'Pergunta além das vendas',
    'Pergunte algo que você, como dono(a), gostaria de saber sobre o negócio, mas que não apareceria ' +
    'em um registro de vendas.');
  var sorteio = form.addMultipleChoiceItem();
  sorteio.setTitle('Em que época do ano você faz aniversário?')
    .setHelpText('Serve apenas para sortear as últimas perguntas.').setRequired(true);

  // Páginas 4 a 6: cada pessoa vê só um grupo de quatro situações (cobertura planejada)
  var paginas = GRUPOS.map(function (g, n) {
    var p = form.addPageBreakItem().setTitle('Últimas quatro perguntas')
      .setHelpText('Leia cada situação e escreva a pergunta que você faria ao assistente. Use as suas ' +
        'próprias palavras, sem copiar o texto da situação.');
    // A navegação de uma quebra vale para quem termina a página ANTERIOR a ela.
    if (n > 0) p.setGoToPage(FormApp.PageNavigationType.SUBMIT);
    g.situacoes.forEach(function (s, k) {
      pergunta(form, 'Situação ' + 'ABC'.charAt(n) + (k + 1), s);
    });
    return p;
  });
  sorteio.setChoices(GRUPOS.map(function (g, n) {
    return sorteio.createChoice(g.nome, paginas[n]);
  }));

  // Planilha de respostas, com data e hora de cada envio
  var planilha = SpreadsheetApp.create('Respostas - coleta Intellix dez 2026');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, planilha.getId());

  // Contas novas criam o formulário como rascunho; nas antigas este método não existe.
  try { form.setPublished(true); } catch (e) { Logger.log('Abra o formulário e clique em Publicar.'); }

  Logger.log('LINK PARA DIVULGAR: ' + form.getPublishedUrl());
  Logger.log('LINK PARA EDITAR (só para o grupo): ' + form.getEditUrl());
  Logger.log('PLANILHA DE RESPOSTAS (só para o grupo): ' + planilha.getUrl());
}

function pergunta(form, titulo, ajuda) {
  form.addTextItem().setTitle(titulo).setHelpText(ajuda).setRequired(true);
}
