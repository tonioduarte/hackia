import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';

void abrirFicha(BuildContext context, Map<String, dynamic> p) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => FichaTela(p['id'] as String)));

/// Seções da ficha detalhada, no mesmo formato do José de exemplo.
const secoesFicha = [
  ('Identificação', 'Nome completo, documentos, cartão SUS, plano de saúde…'),
  ('Comunicação', 'Como falar com a pessoa, como ela pede ajuda…'),
  ('Alimentação', 'O que come, o que evita, restrições, como servir…'),
  ('Mobilidade e prevenção de quedas', 'Andador, cadeira, transferências, banho…'),
  ('Comportamento e humor', 'O que acalma, o que irrita, horários difíceis…'),
  ('Sono', 'Horário, ritual, o que ajuda a dormir…'),
  ('Sinais de alerta (orientações registradas)', 'O que observar e o que fazer…'),
  ('Preferências', 'Do que gosta, do que não gosta, rotinas que importam…'),
];

final _horaRemedio = RegExp(r'\b(\d{1,2})(?:[:h](\d{2}))?\s*h?(?=\s*(,|;|$|\se\s))');

Map<String, dynamic> _lerRemedio(String linha) {
  final hs = [
    for (final m in _horaRemedio.allMatches(linha))
      if (int.parse(m[1]!) < 24) '${m[1]!.padLeft(2, '0')}:${m[2] ?? '00'}',
  ];
  final resto = linha
      .replaceAll(_horaRemedio, '')
      .split(RegExp(r'\s*[,;]\s*|\se\s'))
      .map((x) => x.trim())
      .where((x) => x.isNotEmpty)
      .toList();
  return {
    'nome': resto.isEmpty ? linha.trim() : resto.first,
    'dose': resto.skip(1).join(', '),
    'horarios': hs,
    'como': '',
    'estoque_dias': 30,
  };
}

final _telefone = RegExp(r'[\d()+\s\-]{8,}$');

Future<void> editarPessoa(BuildContext context, [Map<String, dynamic>? p]) async {
  final ficha = (p?['ficha'] as List? ?? []).cast<Map<String, dynamic>>();
  final exemplo = {for (final s in (estado.exemplo['ficha'] as List).cast<Map<String, dynamic>>()) s['titulo']: s};
  final nome = TextEditingController(text: p?['nome'] as String?);
  final relacao = TextEditingController(text: p?['relacao'] as String?);
  final idade = TextEditingController(text: p == null ? null : '${p['idade']}');
  final cond = TextEditingController(text: textos(p?['condicoes']).join(', '));
  final alerg = TextEditingController(text: textos(p?['alergias']).join(', '));
  final cuid = TextEditingController(text: textos(p?['cuidados']).join('\n'));
  final rems = TextEditingController();
  final conts = TextEditingController(
    text: [
      for (final c in (p?['contatos'] as List? ?? []).cast<Map<String, dynamic>>()) '${c['nome']} - ${c['telefone']}',
    ].join('\n'),
  );
  final secoes = {
    for (final (t, _) in secoesFicha)
      t: TextEditingController(text: textos(ficha.where((s) => s['titulo'] == t).firstOrNull?['itens']).join('\n')),
  };
  String dica(String t, String padrao) {
    final ex = textos(exemplo[t]?['itens']);
    return ex.isEmpty ? padrao : 'Ex.: ${ex.first}';
  }

  await folha(context, p == null ? 'Nova pessoa' : 'Editar ${p['nome']}', [
    campo(nome, 'Nome'),
    Row(
      children: [
        Expanded(child: campo(relacao, 'Relação', dica: 'Mãe, filho…')),
        const SizedBox(width: 10),
        SizedBox(width: 110, child: campo(idade, 'Idade', teclado: TextInputType.number)),
      ],
    ),
    campo(cond, 'Condições e deficiências', dica: 'Ex.: Diabetes tipo 2, Hipertensão'),
    campo(alerg, 'Alergias', dica: 'Ex.: Dipirona (separe por vírgula)'),
    campo(cuid, 'Cuidados importantes', dica: 'Um por linha', linhas: 3),
    if (p == null)
      campo(
        rems,
        'Remédios',
        dica: 'Um por linha: nome, dose, horários\nEx.: Metformina 850 mg, 1 comprimido, 08:00, 20:00',
        linhas: 3,
      ),
    campo(
      conts,
      'Contatos de saúde',
      dica: 'Um por linha: nome - telefone\nEx.: Dra. Helena (geriatra) - 11 99999-0000',
      linhas: 2,
    ),
    const Rotulo('Ficha detalhada · uma informação por linha'),
    for (final (t, padrao) in secoesFicha) campo(secoes[t]!, t, dica: dica(t, padrao), linhas: 3),
    Builder(
      builder: (c) => FilledButton(
        onPressed: () {
          if (nome.text.trim().isEmpty) return aviso(c, 'Informe o nome.');
          final padroes = {for (final (t, _) in secoesFicha) t};
          final campos = {
            'nome': nome.text.trim(),
            'relacao': relacao.text.trim(),
            'idade': int.tryParse(idade.text) ?? 0,
            'condicoes': separar(cond.text),
            'alergias': separar(alerg.text),
            'cuidados': linhas(cuid.text),
            'contatos': [
              for (final l in linhas(conts.text))
                {
                  'nome': l.replaceAll(_telefone, '').replaceAll(RegExp(r'[\s\-–:]+$'), '').trim(),
                  'telefone': (_telefone.firstMatch(l)?[0] ?? '').replaceAll(RegExp(r'[^\d+]'), ''),
                },
            ],
            'ficha': [
              for (final (t, _) in secoesFicha)
                if (linhas(secoes[t]!.text).isNotEmpty) {'titulo': t, 'itens': linhas(secoes[t]!.text)},
              for (final s in ficha)
                if (!padroes.contains(s['titulo'])) s,
            ],
          };
          if (p != null) {
            p.addAll(campos);
          } else {
            final cor = coresPessoa[estado.pessoas.length % coresPessoa.length];
            estado.pessoas.add({
              'id': estado.novoId('p', estado.pessoas),
              ...campos,
              'cor': cor[0],
              'texto': cor[1],
              'remedios': [for (final l in linhas(rems.text)) _lerRemedio(l)],
            });
          }
          estado.salvar();
          Navigator.of(c).pop();
        },
        child: const Text('Salvar'),
      ),
    ),
    if (p != null)
      botaoRemover('Remover ${p['nome']}?', () {
        estado.pessoas.remove(p);
        estado.rotina.removeWhere((r) => r['pessoa'] == p['id']);
        for (final s in estado.substituicoes) {
          (s['pessoas'] as List).remove(p['id']);
        }
        Navigator.of(context).popUntil((r) => r.isFirst);
      }),
  ]);
}

Future<void> editarSecao(BuildContext context, Map<String, dynamic> p, [Map<String, dynamic>? secao]) async {
  final titulo = TextEditingController(text: secao?['titulo'] as String?);
  final itens = TextEditingController(text: textos(secao?['itens']).join('\n'));
  await folha(context, secao == null ? 'Nova seção da ficha' : 'Editar seção', [
    campo(titulo, 'Título', dica: 'Alimentação, sono, comunicação, crise…'),
    campo(itens, 'Informações', dica: 'Uma por linha', linhas: 6),
    Builder(
      builder: (c) => FilledButton(
        onPressed: () {
          if (titulo.text.trim().isEmpty || linhas(itens.text).isEmpty) {
            return aviso(c, 'Preencha o título e as informações.');
          }
          final nova = {'titulo': titulo.text.trim(), 'itens': linhas(itens.text)};
          p['ficha'] ??= <dynamic>[];
          secao == null ? (p['ficha'] as List).add(nova) : secao.addAll(nova);
          estado.salvar();
          Navigator.of(c).pop();
        },
        child: const Text('Salvar'),
      ),
    ),
    if (secao != null) botaoRemover('Remover "${secao['titulo']}"?', () => (p['ficha'] as List).remove(secao)),
  ]);
}

Future<void> editarContatoSaude(BuildContext context, Map<String, dynamic> p, [Map<String, dynamic>? atual]) async {
  final nome = TextEditingController(text: atual?['nome'] as String?);
  final tel = TextEditingController(text: atual?['telefone'] as String?);
  await folha(context, atual == null ? 'Novo contato de saúde' : 'Editar contato', [
    campo(nome, 'Nome', dica: 'Médica, escola, clínica…'),
    campo(tel, 'Telefone', teclado: TextInputType.phone),
    Builder(
      builder: (c) => FilledButton(
        onPressed: () {
          if (nome.text.trim().isEmpty || tel.text.trim().isEmpty) return aviso(c, 'Informe nome e telefone.');
          final novo = {'nome': nome.text.trim(), 'telefone': tel.text.replaceAll(RegExp(r'[^\d+]'), '')};
          atual == null ? (p['contatos'] as List).add(novo) : atual.addAll(novo);
          estado.salvar();
          Navigator.of(c).pop();
        },
        child: const Text('Salvar'),
      ),
    ),
    if (atual != null) botaoRemover('Remover ${atual['nome']}?', () => (p['contatos'] as List).remove(atual)),
  ]);
}

class PessoasTela extends StatelessWidget {
  const PessoasTela({super.key});

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) => Scaffold(
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => editarPessoa(context),
        backgroundColor: Cor.floresta,
        foregroundColor: Cor.marfim,
        icon: const Icon(Icons.person_add_alt),
        label: const Text('Nova pessoa'),
      ),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 12, 20, 100),
          children: [
            const Entrada(child: Titulo('Pessoas cuidadas', 'Toque para abrir a ficha completa.')),
            const SizedBox(height: 16),
            if (estado.pessoas.isEmpty)
              const Vazio(Icons.favorite_border, 'Ninguém cadastrado ainda. Toque em Nova pessoa ou veja o exemplo.'),
            for (final (k, p) in [...estado.pessoas, if (!estado.demo) estado.exemplo].indexed)
              Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Entrada(
                  ordem: k + 1,
                  child: Cartao(
                    onTap: () => abrirFicha(context, p),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            AvatarPessoa(p),
                            const SizedBox(width: 12),
                            Expanded(
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Row(
                                    children: [
                                      Flexible(child: Text(p['nome'] as String, style: serif(25))),
                                      if (p['id'] == Estado.exemploId) ...[
                                        const SizedBox(width: 8),
                                        const Etiqueta('Exemplo', fundo: Cor.pedra, cor: Cor.tinta),
                                      ],
                                    ],
                                  ),
                                  Text('${p['relacao']} · ${p['idade']} anos', style: sans(13, cor: Cor.suave)),
                                ],
                              ),
                            ),
                            const Icon(Icons.chevron_right, color: Cor.suave),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Wrap(
                          spacing: 6,
                          runSpacing: 6,
                          children: [
                            for (final c in textos(p['condicoes'])) Etiqueta(c),
                            for (final a in textos(p['alergias'])) Etiqueta(a, alerta: true),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    ),
  );
}

class FichaTela extends StatelessWidget {
  const FichaTela(this.id, {super.key});
  final String id;

  Widget _secao(int ordem, String titulo, IconData icone, Widget corpo, [VoidCallback? tocar]) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: Entrada(
      ordem: ordem,
      child: Cartao(
        onTap: tocar,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Icon(icone, size: 19, color: Cor.floresta),
                const SizedBox(width: 8),
                Expanded(child: Text(titulo, style: serif(21))),
                if (tocar != null) const Icon(Icons.edit_outlined, size: 17, color: Cor.suave),
              ],
            ),
            const SizedBox(height: 10),
            corpo,
          ],
        ),
      ),
    ),
  );

  Widget _itens(List<String> itens) => Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      for (final i in itens)
        Padding(
          padding: const EdgeInsets.only(bottom: 7),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Container(
                margin: const EdgeInsets.only(top: 7, right: 10),
                width: 6,
                height: 6,
                decoration: const BoxDecoration(color: Cor.menta, shape: BoxShape.circle),
              ),
              Expanded(child: Text(i, style: sans(14, altura: 1.45))),
            ],
          ),
        ),
    ],
  );

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) {
      final p = estado.pessoa(id);
      if (p == null) return const Scaffold();
      final ex = id == Estado.exemploId;
      final fundo = corHex(p['cor'] as String?);
      final texto = corHex(p['texto'] as String?, Cor.marfim);
      final remedios = (p['remedios'] as List).cast<Map<String, dynamic>>();
      final rotina = (ex ? estado.rotinaExemplo : estado.rotina).where((r) => r['pessoa'] == id).toList();
      final ficha = (p['ficha'] as List? ?? []).cast<Map<String, dynamic>>();
      final contatos = (p['contatos'] as List).cast<Map<String, dynamic>>();
      var o = 0;
      return Scaffold(
        body: CustomScrollView(
          slivers: [
            SliverAppBar(
              pinned: true,
              expandedHeight: 210,
              backgroundColor: fundo,
              foregroundColor: texto,
              actions: [
                if (!ex)
                  IconButton(
                    tooltip: 'Editar',
                    icon: const Icon(Icons.edit_outlined),
                    onPressed: () => editarPessoa(context, p),
                  ),
                IconButton(
                  tooltip: 'Compartilhar ficha',
                  icon: const Icon(Icons.ios_share),
                  onPressed: () => SharePlus.instance.share(
                    ShareParams(text: estado.fichaTexto(p), subject: 'Ficha de cuidado: ${p['nome']}'),
                  ),
                ),
              ],
              flexibleSpace: FlexibleSpaceBar(
                titlePadding: const EdgeInsetsDirectional.only(start: 56, bottom: 14),
                title: Text(ex ? '${p['nome']} · Exemplo' : p['nome'] as String, style: serif(26, cor: texto)),
                background: Stack(
                  children: [
                    Positioned(
                      right: -40,
                      top: -30,
                      child: Container(
                        width: 200,
                        height: 200,
                        decoration: BoxDecoration(shape: BoxShape.circle, color: texto.withValues(alpha: .08)),
                      ),
                    ),
                    Positioned(
                      left: 22,
                      bottom: 56,
                      child: Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.all(3),
                            decoration: BoxDecoration(shape: BoxShape.circle, color: texto.withValues(alpha: .3)),
                            child: AvatarPessoa(p, tamanho: 58),
                          ),
                          const SizedBox(width: 14),
                          Text(
                            '${p['relacao']} · ${p['idade']} anos',
                            style: sans(14, cor: texto.withValues(alpha: .85)),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
            SliverPadding(
              padding: const EdgeInsets.fromLTRB(18, 18, 18, 32),
              sliver: SliverList.list(
                children: [
                  _secao(
                    o++,
                    'Condições',
                    Icons.health_and_safety_outlined,
                    textos(p['condicoes']).isEmpty
                        ? Text('Nenhuma condição informada.', style: sans(14, cor: Cor.suave))
                        : Wrap(
                            spacing: 6,
                            runSpacing: 6,
                            children: [for (final c in textos(p['condicoes'])) Etiqueta(c)],
                          ),
                    ex ? null : () => editarPessoa(context, p),
                  ),
                  _secao(
                    o++,
                    'Alergias',
                    Icons.warning_amber_rounded,
                    textos(p['alergias']).isEmpty
                        ? Text('Nenhuma alergia informada.', style: sans(14, cor: Cor.suave))
                        : Wrap(
                            spacing: 6,
                            runSpacing: 6,
                            children: [for (final a in textos(p['alergias'])) Etiqueta(a, alerta: true)],
                          ),
                  ),
                  if (remedios.isNotEmpty)
                    _secao(
                      o++,
                      'Remédios',
                      Icons.medication_outlined,
                      _itens([
                        for (final r in remedios)
                          '${r['nome']} · ${r['dose']} · ${textos(r['horarios']).isEmpty ? 'só quando precisar' : textos(r['horarios']).join(', ')}. ${r['como']}',
                      ]),
                    ),
                  if (rotina.isNotEmpty)
                    _secao(
                      o++,
                      'Rotina',
                      Icons.calendar_today_outlined,
                      _itens([
                        for (final r in rotina)
                          '${r['titulo']}: ${textos(r['dias']).map((d) => diasNome[d]!.substring(0, 3)).join(', ')}, ${r['inicio']}–${r['fim']}',
                      ]),
                    ),
                  _secao(
                    o++,
                    'Cuidados importantes',
                    Icons.favorite_border,
                    textos(p['cuidados']).isEmpty
                        ? Text('Nenhum cuidado cadastrado ainda.', style: sans(14, cor: Cor.suave))
                        : _itens(textos(p['cuidados'])),
                    ex ? null : () => editarPessoa(context, p),
                  ),
                  for (final s in ficha)
                    _secao(
                      o++,
                      s['titulo'] as String,
                      Icons.notes_rounded,
                      _itens(textos(s['itens'])),
                      ex ? null : () => editarSecao(context, p, s),
                    ),
                  if (contatos.isNotEmpty)
                    _secao(
                      o++,
                      'Contatos',
                      Icons.call_outlined,
                      Column(
                        children: [
                          for (final c in contatos)
                            ListTile(
                              contentPadding: EdgeInsets.zero,
                              onTap: ex ? null : () => editarContatoSaude(context, p, c),
                              title: Text(c['nome'] as String, style: sans(14, peso: FontWeight.w500)),
                              subtitle: Text(c['telefone'] as String, style: sans(12.5, cor: Cor.suave)),
                              trailing: IconButton.filledTonal(
                                style: IconButton.styleFrom(backgroundColor: Cor.mentaClara),
                                icon: const Icon(Icons.call, color: Cor.floresta, size: 20),
                                onPressed: () => launchUrl(Uri.parse('tel:${c['telefone']}')),
                              ),
                            ),
                        ],
                      ),
                    ),
                  if (ex)
                    Cartao(
                      cor: Cor.menta,
                      child: Text(
                        'Este é um exemplo para você se inspirar. Ele não entra na sua rotina nem nos guias.',
                        style: sans(13.5),
                      ),
                    )
                  else
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      alignment: WrapAlignment.center,
                      children: [
                        ActionChip(
                          avatar: const Icon(Icons.add, size: 18, color: Cor.floresta),
                          label: const Text('Seção da ficha'),
                          onPressed: () => editarSecao(context, p),
                        ),
                        ActionChip(
                          avatar: const Icon(Icons.add_call, size: 18, color: Cor.floresta),
                          label: const Text('Contato de saúde'),
                          onPressed: () => editarContatoSaude(context, p),
                        ),
                        ActionChip(
                          avatar: const Icon(Icons.medication_outlined, size: 18, color: Cor.floresta),
                          label: const Text('Remédio'),
                          onPressed: () {
                            Navigator.of(context).popUntil((r) => r.isFirst);
                            abaAtual.value = 3;
                          },
                        ),
                      ],
                    ),
                  const SizedBox(height: 12),
                  OutlinedButton.icon(
                    onPressed: () => SharePlus.instance.share(
                      ShareParams(text: estado.fichaTexto(p), subject: 'Ficha de cuidado: ${p['nome']}'),
                    ),
                    icon: const Icon(Icons.description_outlined),
                    label: const Text('Compartilhar como documento'),
                  ),
                  const Apoio(),
                ],
              ),
            ),
          ],
        ),
      );
    },
  );
}
