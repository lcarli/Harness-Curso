const {PDFDocument, StandardFonts, rgb} = require('pdf-lib');
const fs = require('node:fs');
const path = require('node:path');
const output = path.join(__dirname, '..', 'laboratorio', 'dados');
const topics = [
  ['Apresentação e escopo', 'O Café Aurora é um estabelecimento fictício usado em um laboratório de IA. Este manual descreve procedimentos internos, não acontecimentos em tempo real. A versão didática tem 24 páginas; a versão extensa acrescenta fichas operacionais. As páginas 1 a 24 têm o mesmo conteúdo nas duas versões. O documento não informa quem criou a identidade visual do café.'],
  ['Papéis da equipe', 'A pessoa responsável pelo turno distribui as atividades entre atendimento, cozinha e apoio. O caixa confirma pagamentos; a cozinha acompanha o preparo; o apoio verifica mesas e materiais. Uma ausência exige redistribuição registrada, sem atribuir duas tarefas simultâneas incompatíveis à mesma pessoa. Mudanças de escala são comunicadas ao responsável do dia, não aos clientes.'],
  ['Horários de funcionamento', 'O atendimento ao público ocorre de segunda a sexta das 7h às 19h e aos sábados das 8h às 16h. Aos domingos o café permanece fechado. Feriados precisam de comunicado específico: o horário normal não comprova abertura em um feriado. A equipe prepara o salão antes da abertura e confere o fechamento depois do último atendimento.'],
  ['Recepção e fila', 'A recepção identifica pedidos para consumo no salão e para viagem. A fila segue a ordem de chegada, respeitados os atendimentos prioritários previstos nas orientações do local. Um item indisponível deve ser informado antes do pagamento. A equipe não anuncia um tempo de preparo sem confirmar a fila da cozinha. Dúvidas sobre cobrança são encaminhadas ao caixa.'],
  ['Cardápio e preços', 'O café espresso custa R$ 6,00; o cappuccino, R$ 11,00. O pão de queijo custa R$ 4,50 por unidade; o croissant, R$ 9,00; a fatia de bolo de cenoura, R$ 8,00. Os valores são fictícios e valem para esta edição. A equipe verifica a versão do cardápio antes de responder sobre preços. Não há autorização para criar descontos por conta própria.'],
  ['Ingredientes e alergênicos', 'O croissant contém trigo e leite. O pão de queijo é preparado sem farinha de trigo, mas pode haver contato cruzado na cozinha compartilhada. A equipe não deve garantir ausência de glúten ou segurança para uma condição clínica. Dúvidas específicas sobre ingredientes são conferidas na ficha técnica do lote. Uma preferência alimentar não substitui orientação de saúde.'],
  ['Acessibilidade e circulação', 'O corredor de acesso deve permanecer livre. A equipe oferece auxílio quando solicitado e confirma a preferência da pessoa antes de mover objetos pessoais. Materiais de limpeza não podem bloquear portas. A organização das mesas deve preservar o trajeto até o balcão. Qualquer obstáculo temporário precisa ser removido ou comunicado ao responsável pelo salão.'],
  ['Wi-Fi e ambiente', 'A rede para visitantes se chama Aurora_Clientes. A senha vigente é informada no balcão, após a conferência do aviso local; este documento não contém senhas. O ambiente tem tomadas nas mesas laterais. Chamadas de vídeo devem usar fones. A equipe evita prometer velocidade de internet ou disponibilidade de uma mesa em um horário futuro.'],
  ['Meios de pagamento', 'São aceitos Pix, cartão de débito e cartão de crédito. Não são aceitos cheques nem vale-refeição nesta edição. O caixa confirma a aprovação no sistema antes de concluir o atendimento. Um comprovante apresentado pelo cliente, isoladamente, não autoriza marcar a operação como liquidada. Divergências ficam registradas para conferência do responsável.'],
  ['Abertura e fechamento do caixa', 'A abertura registra o fundo inicial e a identificação do turno. No fechamento, o operador compara os totais por meio de pagamento com os comprovantes do sistema. Ajustes exigem justificativa, data e conferência. Valores de exemplo não representam saldo atual. Nenhuma anotação deste manual autoriza a realização automática de uma transação financeira.'],
  ['Higienização das superfícies', 'As superfícies de contato com alimentos são higienizadas no início do turno e quando houver troca de atividade que exija limpeza. Produtos devem seguir a diluição indicada pelo fabricante, sem misturas improvisadas. A aplicação ocorre longe de alimentos expostos. O registro aponta área, horário e responsável. Um problema recorrente é encaminhado para revisão do processo.'],
  ['Controle de estoque', 'O estoque atual é consultado no registro operacional, não neste PDF. Quantidades mudam durante o atendimento; um exemplo didático não comprova disponibilidade. A equipe registra perdas e movimentações conforme o procedimento local. O recebimento físico é conferido antes da atualização do saldo. Divergências exigem nova contagem e não devem ser corrigidas por suposição.'],
  ['Recebimento de fornecedores', 'O recebimento confere identificação do fornecedor, integridade da embalagem, prazo de validade e documento de entrega. Um produto fora das condições acordadas fica separado até decisão do responsável. O registro deve distinguir o que foi entregue do que foi aceito. A equipe não utiliza material sem identificação suficiente para rastrear sua origem.'],
  ['Agenda de manutenção', 'Equipamentos têm uma ficha com identificação, inspeções e ocorrências. Um ruído incomum ou falha deve ser registrado e comunicado. A equipe não desmonta componentes energizados. Atividades técnicas são realizadas por profissional autorizado. A data prevista de uma visita não comprova que o reparo foi concluído; o encerramento exige evidência na ficha.'],
  ['Organização de eventos', 'Eventos no salão dependem da capacidade e da disponibilidade confirmadas pelo responsável. A consulta deve informar data, duração, quantidade de participantes e recursos necessários. Uma conversa inicial não constitui reserva. A equipe distingue o uso do espaço da contratação de itens do cardápio. Qualquer condição especial precisa ser formalizada antes de uma confirmação ao cliente.'],
  ['Embalagens e retirada', 'Itens para viagem recebem embalagem adequada à categoria do alimento e identificação para o atendimento. A conferência no balcão compara o conteúdo com o registro confirmado pelo caixa. A equipe não presume que dois pacotes pertencem à mesma pessoa. Material danificado é separado para substituição. O registro de retirada não equivale a uma promessa de entrega domiciliar.'],
  ['Encomendas', 'Toda encomenda precisa ser feita com no mínimo 24 horas de antecedência. Pedidos acima de 50 unidades exigem sinal de 30% do valor total, pago via Pix no momento da confirmação. Pedidos de exatamente 50 unidades não entram nessa regra de sinal. A retirada ocorre no balcão, no horário combinado; não fazemos entregas. Cancelamentos com menos de 12 horas de antecedência não têm o sinal devolvido. Antes de concluir, confirme a quantidade encomendada, e não o número total de convidados de um evento.'],
  ['Trocas e reclamações', 'Uma reclamação é ouvida sem atribuir culpa antes da verificação. A equipe confere o item e o registro de atendimento. Produtos com problema de qualidade são encaminhados ao responsável para avaliação de troca ou devolução conforme o caso. Preferências pessoais e defeitos devem ser registrados de forma distinta. Não há autorização para inventar condições que não estejam documentadas.'],
  ['Programa de fidelidade', 'O programa didático registra uma marca a cada bebida elegível comprada. Com dez marcas, o cliente pode solicitar um espresso. A conferência precede o benefício; marcas não são convertidas em dinheiro. A promoção não se acumula com condições especiais não previstas. A equipe verifica a versão vigente do regulamento antes de explicar o programa.'],
  ['Reservas de mesa', 'Consultas sobre mesa informam dia, faixa de horário e quantidade de pessoas. O atendimento só confirma disponibilidade depois de verificar a agenda do salão. Não existe garantia de uma mesa específica baseada apenas em um pedido verbal. Alterações de horário são comunicadas ao responsável. Este manual descreve o procedimento, mas não contém a agenda atual.'],
  ['Resíduos e sustentabilidade', 'A separação distingue recicláveis limpos, resíduos orgânicos e rejeitos conforme a sinalização local. Caixas não podem bloquear a circulação. Um recipiente com identificação apagada precisa de correção antes do uso. O controle acompanha volume e frequência de coleta para apoiar melhorias. Metas de redução são acompanhadas por período, sem alterar regras de higiene.'],
  ['Integração de novos colaboradores', 'A integração apresenta o espaço, os responsáveis e os registros usados no turno. A pessoa acompanha uma execução orientada antes de assumir uma atividade sozinha. A conclusão de uma leitura não comprova domínio prático. Dúvidas são anotadas para revisão. Mudanças de procedimento exigem atualização do material e orientação à equipe afetada.'],
  ['Registros e versões', 'Toda ficha identifica a edição do procedimento utilizado. Uma cópia antiga fica marcada como substituída e não deve orientar um novo atendimento. A atualização de um arquivo exige reconstruir o índice de busca usado pelo assistente. Uma resposta precisa indicar sua fonte e página. A existência de um trecho recuperado não garante que ele seja relevante para a pergunta.'],
  ['Ocorrências e comunicação', 'Uma ocorrência registra o que foi observado, quando aconteceu e quem recebeu a comunicação. O relato distingue fato confirmado de hipótese. A equipe procura o responsável de turno e segue os procedimentos aplicáveis ao local. O material é fictício e não substitui instruções profissionais para emergências. Não há informações sobre autores de símbolos gráficos neste manual.']
];
const routine = 'Procedimento da equipe: antes de executar a atividade, confira a identificação do local e a edição deste material. Observe as condições reais do atendimento. Se houver divergência, registre a situação e procure a pessoa responsável pelo turno. Uma instrução de procedimento não comprova que uma ação já foi executada. Não complete campos com valores imaginados.';
const evidence = 'Conferência e registro: descreva somente o que foi verificado, indique data e responsável e preserve a distinção entre orientação geral e dado operacional. Na consulta assistida por IA, use arquivo e página para conferir a evidência. Se o trecho não responder à pergunta, reconheça a limitação e procure uma fonte adequada. Este conteúdo foi produzido originalmente para ensino e usa apenas situações fictícias.';
function color(hex) {return rgb(...hex.match(/../g).map(x=>parseInt(x,16)/255));}
function wrap(text,font,size,width) {
  const result=[]; let current='';
  for(const word of text.split(/\s+/)) {
    const candidate=current?current+' '+word:word;
    if(font.widthOfTextAtSize(candidate,size)>width && current) {result.push(current);current=word;} else current=candidate;
  }
  if(current) result.push(current); return result;
}
async function generate(extended) {
  const pdf=await PDFDocument.create();
  pdf.setTitle(extended?'Manual Aurora - edição extensa':'Manual Aurora - laboratório');
  pdf.setAuthor('Curso IA na Prática - material fictício original');
  pdf.setCreationDate(new Date('2026-11-30T00:00:00Z')); pdf.setModificationDate(new Date('2026-11-30T00:00:00Z'));
  const regular=await pdf.embedFont(StandardFonts.Helvetica), bold=await pdf.embedFont(StandardFonts.HelveticaBold);
  const pages=[...topics];
  if(extended) for(let i=1;i<=96;i++) pages.push([`Anexo operacional ${String(i).padStart(3,'0')}`,
    `Ficha fictícia da unidade A${String(i).padStart(3,'0')}, ciclo ${1+i%12}. A inspeção cobre identificação de utensílios, conservação de prateleiras e organização de materiais de apoio. Foram registradas ${i%7} observações para acompanhamento e ${2+i%4} verificações programadas. O código de rastreio é AUR-${2026+i}-${String(i*17).padStart(4,'0')}. Estes números pertencem a esta ficha, não são saldos de estoque nem condições comerciais. A ação de acompanhamento prevê revisar a sinalização, confirmar a limpeza da área e comparar o registro com a execução observada. O preenchimento de uma ficha não altera políticas descritas nas páginas temáticas do manual.`]);
  pages.forEach(([title,body],index)=>{
    const page=pdf.addPage([595.28,841.89]);
    page.drawRectangle({x:0,y:0,width:595.28,height:841.89,color:color('F4F6FA')});
    page.drawRectangle({x:0,y:773,width:595.28,height:69,color:color('0B1B33')});
    page.drawText('CAFÉ AURORA  |  MANUAL OPERACIONAL',{x:46,y:802,size:11,font:bold,color:color('FFFFFF')});
    page.drawText('LABORATÓRIO DE FONTES E INTEGRAÇÕES',{x:46,y:785,size:8,font:regular,color:color('AFC3DD')});
    let y=729;
    for(const line of wrap(title,bold,21,503)) {page.drawText(line,{x:46,y,size:21,font:bold,color:color('14202E')});y-=27;}
    y-=17;
    for(const [heading,paragraph] of [['Orientação',body],['Execução',routine],['Evidências',evidence]]) {
      page.drawText(heading,{x:46,y,size:10,font:bold,color:color('0F6CBD')});y-=20;
      for(const line of wrap(paragraph,regular,10.5,503)) {page.drawText(line,{x:46,y,size:10.5,font:regular,color:color('14202E')});y-=16;}
      y-=24;
    }
    if(y<55) throw new Error(`Conteúdo fora da página ${index+1}: ${y}`);
    page.drawRectangle({x:46,y:43,width:15,height:3,color:color('FFB900')});
    page.drawText('Edição 1.0 | Dados fictícios | IA na Prática',{x:70,y:42,size:8,font:regular,color:color('4A5568')});
    page.drawText(`${index+1} / ${pages.length}`,{x:510,y:42,size:8,font:regular,color:color('4A5568')});
  });
  const name=extended?'manual_aurora_extenso.pdf':'manual_aurora.pdf';
  fs.mkdirSync(output,{recursive:true});fs.writeFileSync(path.join(output,name),await pdf.save());
  console.log(`${name}: ${pages.length} páginas`);
}
(async()=>{await generate(false);await generate(true);})().catch(error=>{console.error(error);process.exitCode=1;});
