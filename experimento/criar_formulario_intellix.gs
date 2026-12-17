/**
 * SCRIPT EFETIVAMENTE USADO NA COLETA (formulário publicado em 15/12/2026 pela conta intellix3@gmail.com,
 * respostas de 16/12/2026, 14h11, a 16/12/2026, 21h18; aceitação de respostas encerrada às 23h26).
 *
 * Alterações feitas no editor do Google Forms depois da criação por este script:
 *   1. 15/12/2026: retirada a pergunta "Você respondeu ao formulário anterior do Intellix, em novembro
 *      ou dezembro de 2026?" (página 2). Nenhuma resposta foi coletada com ela.
 *   2. 15/12/2026: corrigidos no termo os nomes completos dos autores (já corrigidos abaixo).
 *   3. 16/12/2026: a pergunta "Você participou do desenvolvimento do Intellix ou já viu perguntas de
 *      exemplo do sistema?" passou a ser "Você faz parte da equipe que desenvolveu o Intellix?",
 *      com as mesmas opções (Não, Sim), porque participantes externos a interpretaram como
 *      "participar da pesquisa".
 *
 * Este arquivo substitui a versão anterior de criar_formulario_intellix.gs, que não chegou a ser publicada.
 */
/**
 * Intellix: formulário de coleta do conjunto de teste confirmatório (dezembro/2026).
 *
 * Cria um formulário NOVO (não altera o de novembro) e uma planilha ligada a ele.
 *
 * Estrutura:
 *   Página 1  Termo de Consentimento Livre e Esclarecido (TCLE). "Não concordo" encerra.
 *   Página 2  Identificação e perfil (e-mail obrigatório, para rastreabilidade e
 *             para agrupar as perguntas por autor; não é publicado).
 *   Página 3  Parte 1, amostra natural: até 5 perguntas livres.
 *   Página 4  Escolha do bloco da Parte 2 pelo mês de aniversário.
 *   Páginas 5 a 7  Parte 2, amostra com cobertura planejada: 5 situações por bloco,
 *             descritas como necessidades, sem frases-modelo.
 *
 * Limite por autor: 10 perguntas (5 livres + 5 situações).
 *
 * Como usar: script.google.com → Novo projeto → apague o conteúdo → cole este
 * arquivo → salve → selecione a função criarFormulario → Executar → autorize.
 * Os links aparecem em "Registro de execução".
 */
function criarFormulario() {
  var form = FormApp.create('Intellix: como você perguntaria sobre as vendas de uma loja? (dezembro/2026)');

  form.setDescription(
    'Pesquisa acadêmica do Trabalho de Conclusão de Curso de Ciência da Computação da UNIP. ' +
    'Leva de 5 a 8 minutos. Leia o termo abaixo antes de começar.'
  );
  form.setCollectEmail(false); // o e-mail é pedido em uma pergunta própria, com validação
  form.setAllowResponseEdits(false);
  form.setPublishingSummary(false);
  form.setShowLinkToRespondAgain(false);
  form.setProgressBar(true);
  form.setConfirmationMessage(
    'Obrigado! Suas perguntas foram registradas. Sua participação ajuda diretamente o nosso trabalho.'
  );

  // ---------------------------------------------------------------- Página 1: TCLE
  form.addSectionHeaderItem()
    .setTitle('Termo de Consentimento Livre e Esclarecido')
    .setHelpText(
      'Você está sendo convidado(a) a participar, de forma voluntária, de uma pesquisa do Trabalho de ' +
      'Conclusão de Curso "Intellix", do curso de Ciência da Computação da Universidade Paulista (UNIP), ' +
      'realizado por Amanda Eleoterio Silva, Erik Alves Gonçalves, Ilana dos Santos Caetano da Silva e ' +
      'Maria Luiza dos Anjos Santos, sob orientação da ' +
      'Profa. Ma. Stephany Oliveira.\n\n' +
      'OBJETIVO: avaliar como um assistente de análise de vendas interpreta perguntas escritas livremente ' +
      'por pessoas que não participaram do seu desenvolvimento.\n\n' +
      'O QUE VOCÊ VAI FAZER: escrever algumas perguntas sobre as vendas de uma loja fictícia, do jeito que ' +
      'você perguntaria no dia a dia. Você não vai usar o sistema nem ver respostas dele.\n\n' +
      'RISCOS E BENEFÍCIOS: os riscos são mínimos, limitados ao tempo gasto (de 5 a 8 minutos). Não há ' +
      'benefício direto nem pagamento; sua participação contribui para a pesquisa acadêmica.\n\n' +
      'PARTICIPAÇÃO VOLUNTÁRIA: você pode desistir a qualquer momento, sem nenhum prejuízo, apenas fechando ' +
      'o formulário. Depois do envio, pode pedir a exclusão das suas perguntas pelo e-mail ' +
      'erik.goncalves2@aluno.unip.br até a entrega do trabalho.\n\n' +
      'USO DOS DADOS: o e-mail é pedido apenas para identificar as perguntas de uma mesma pessoa e para ' +
      'garantir a rastreabilidade da coleta; ele não será publicado nem compartilhado. As perguntas poderão ' +
      'aparecer no trabalho escrito e no repositório do projeto, sem qualquer identificação de quem as ' +
      'escreveu. Não escreva dados reais de empresas nem dados pessoais nas perguntas.\n\n' +
      'CONTATO: erik.goncalves2@aluno.unip.br'
    );

  var consentimento = form.addMultipleChoiceItem()
    .setTitle('Declaro que tenho 18 anos ou mais, que li o termo acima e que:')
    .setRequired(true);
  // As escolhas com navegação são definidas depois que a página 2 existir.

  // ---------------------------------------------------------------- Página 2: identificação
  var pag2 = form.addPageBreakItem().setTitle('Identificação e perfil');

  form.addTextItem()
    .setTitle('Seu e-mail')
    .setHelpText('Usado só para rastreabilidade e para agrupar as perguntas de uma mesma pessoa. Não será publicado.')
    .setValidation(FormApp.createTextValidation()
      .setHelpText('Digite um e-mail válido.')
      .requireTextIsEmail()
      .build())
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('Qual é a sua relação com a UNIP?')
    .setChoiceValues([
      'Aluno(a) da UNIP',
      'Professor(a) da UNIP',
      'Sem vínculo com a UNIP'
    ])
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('Em qual área você trabalha?')
    .setChoiceValues([
      'Comércio ou varejo',
      'Administrativo ou financeiro',
      'Vendas ou atendimento',
      'Tecnologia',
      'Não trabalho no momento',
      'Outra'
    ])
    .setRequired(false);

  form.addMultipleChoiceItem()
    .setTitle('No seu trabalho, você costuma consultar relatórios ou planilhas de vendas?')
    .setChoiceValues(['Sim, com frequência', 'Às vezes', 'Não'])
    .setRequired(false);

  // Critérios de inclusão e de independência em relação aos conjuntos anteriores.
  form.addMultipleChoiceItem()
    .setTitle('Você participou do desenvolvimento do Intellix ou já viu perguntas de exemplo do sistema?')
    .setChoiceValues(['Não', 'Sim'])
    .setRequired(true);

  form.addMultipleChoiceItem()
    .setTitle('Você respondeu ao formulário anterior do Intellix, em novembro ou dezembro de 2026?')
    .setChoiceValues(['Não', 'Sim', 'Não lembro'])
    .setRequired(true);

  // ---------------------------------------------------------------- Página 3: Parte 1 (natural)
  var pag3 = form.addPageBreakItem()
    .setTitle('Parte 1: suas perguntas')
    .setHelpText(
      'Imagine que você é dono(a) ou gerente de uma loja fictícia e pode perguntar qualquer coisa sobre as ' +
      'vendas dela a um assistente, do jeito que você escreveria no dia a dia. Não existe pergunta certa ou ' +
      'errada, e você não precisa se preocupar com o formato.\n\n' +
      'SOBRE A LOJA (FICTÍCIA)\n' +
      '• vende cerca de 40 produtos, em 8 categorias: acessórios, alimentos, bebidas, beleza, calçados, casa, ' +
      'eletrônicos e vestuário;\n' +
      '• vende em 4 canais: loja física, site, marketplace e WhatsApp;\n' +
      '• aceita 5 formas de pagamento: pix, dinheiro, boleto, cartão de crédito e cartão de débito;\n' +
      '• tem 6 vendedores e cerca de 130 clientes;\n' +
      '• tem o registro das vendas de janeiro de 2023 a dezembro de 2026.\n\n' +
      'Escreva cada pergunta em um campo separado. As duas primeiras são obrigatórias.'
    );

  var livres = ['1ª pergunta', '2ª pergunta', '3ª pergunta', '4ª pergunta', '5ª pergunta'];
  for (var i = 0; i < livres.length; i++) {
    form.addTextItem().setTitle('Parte 1, ' + livres[i]).setRequired(i < 2);
  }

  // ---------------------------------------------------------------- Página 4: escolha do bloco
  var pag4 = form.addPageBreakItem()
    .setTitle('Parte 2: algumas situações')
    .setHelpText(
      'Agora vamos descrever algumas situações. Para cada uma, escreva a pergunta que você faria ao ' +
      'assistente, com as suas palavras. Para dividir as situações entre os participantes, usamos o mês do ' +
      'seu aniversário.'
    );

  var bloco = form.addMultipleChoiceItem()
    .setTitle('Em que mês você faz aniversário?')
    .setRequired(true);

  // ---------------------------------------------------------------- Páginas 5 a 7: blocos
  var situacoesA = [
    'Você quer saber quanto dinheiro a loja recebeu com vendas em algum período.',          // total_vendas_periodo
    'Você quer descobrir quais itens são os campeões de venda.',                            // top_produtos
    'Você quer saber quanto, em média, um cliente gasta em cada compra.',                   // ticket_medio
    'Você quer saber quantas vendas a loja fez em algum período.',                          // quantidade_vendas
    'Você quer saber alguma coisa sobre a loja que talvez não esteja no registro de vendas.' // fora do escopo
  ];
  var situacoesB = [
    'Você quer saber quem são os clientes mais importantes para a loja.',                   // top_clientes
    'Você quer saber como foi o trabalho de um dos vendedores.',                            // desempenho_vendedor
    'Você quer encontrar itens que ficaram parados, sem vender.',                           // produtos_sem_saida
    'Você quer colocar dois períodos lado a lado para ver as diferenças.',                  // comparacao_periodos
    'Você está com pressa e manda uma pergunta bem curta, como numa mensagem rápida.'       // incompleta
  ];
  var situacoesC = [
    'Você quer saber se as vendas melhoraram ou pioraram de um momento para outro.',        // variacao_periodo
    'Você quer saber por onde os clientes mais compram.',                                   // vendas_por_canal
    'Você quer saber que tipo de produto vende mais.',                                      // vendas_por_categoria
    'Você quer saber como os clientes preferem pagar.',                                     // vendas_por_pagamento
    'Você quer ter uma ideia geral de como a loja está indo.'                               // ambígua
  ];

  var pagA = criarBloco(form, 'Parte 2, bloco A', situacoesA);
  var pagB = criarBloco(form, 'Parte 2, bloco B', situacoesB);
  var pagC = criarBloco(form, 'Parte 2, bloco C', situacoesC);

  // Ao terminar o bloco A ou o B, o formulário é enviado (não passa pelos outros blocos).
  pagB.setGoToPage(FormApp.PageNavigationType.SUBMIT);
  pagC.setGoToPage(FormApp.PageNavigationType.SUBMIT);

  // ---------------------------------------------------------------- Navegação
  consentimento.setChoices([
    consentimento.createChoice('Concordo em participar', pag2),
    consentimento.createChoice('Não concordo em participar', FormApp.PageNavigationType.SUBMIT)
  ]);

  bloco.setChoices([
    bloco.createChoice('Janeiro, fevereiro, março ou abril', pagA),
    bloco.createChoice('Maio, junho, julho ou agosto', pagB),
    bloco.createChoice('Setembro, outubro, novembro ou dezembro', pagC)
  ]);

  // ---------------------------------------------------------------- Planilha
  var planilha = SpreadsheetApp.create('Intellix: respostas do teste confirmatório (dezembro/2026)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, planilha.getId());

  Logger.log('Link para enviar às pessoas: ' + form.getPublishedUrl());
  Logger.log('Link para editar o formulário: ' + form.getEditUrl());
  Logger.log('Planilha de respostas: ' + planilha.getUrl());
}

/** Cria uma página com 5 situações, cada uma com um campo de resposta curta. */
function criarBloco(form, titulo, situacoes) {
  var pagina = form.addPageBreakItem()
    .setTitle(titulo)
    .setHelpText('Para cada situação, escreva a pergunta que você faria ao assistente. As situações são opcionais, mas cada resposta ajuda muito.');
  for (var i = 0; i < situacoes.length; i++) {
    form.addTextItem()
      .setTitle(titulo.replace('Parte 2, ', '') + ', situação ' + (i + 1))
      .setHelpText(situacoes[i])
      .setRequired(false);
  }
  return pagina;
}
