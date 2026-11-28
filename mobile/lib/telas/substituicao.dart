import 'package:material_ui/material_ui.dart';
import 'package:url_launcher/url_launcher.dart';

import '../api.dart';
import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';
import 'rotina.dart';
import 'whatsapp.dart';

class SubstituicaoTela extends StatelessWidget {
  const SubstituicaoTela({super.key});

  Future<void> _contato(BuildContext context, [Map<String, dynamic>? atual]) async {
    final nome = TextEditingController(text: atual?['nome'] as String?);
    final rel = TextEditingController(text: atual?['relacao'] as String?);
    final tel = TextEditingController(text: atual?['telefone'] as String?);
    final disp = TextEditingController(text: atual?['disponibilidade'] as String?);
    await folha(context, atual == null ? 'Novo contato' : 'Editar contato', [
      campo(nome, 'Nome'),
      campo(rel, 'Relação', dica: 'Irmã, vizinha, diarista…'),
      campo(tel, 'WhatsApp com DDD', teclado: TextInputType.phone),
      campo(disp, 'Quando costuma poder', dica: 'Sábados, depois das 16h…'),
      Builder(
        builder: (c) => FilledButton(
          onPressed: () {
            if (nome.text.trim().isEmpty || tel.text.trim().isEmpty) return aviso(c, 'Informe nome e WhatsApp.');
            var numero = tel.text.replaceAll(RegExp(r'\D'), '');
            if (!numero.startsWith('55')) numero = '55$numero';
            final campos = {
              'nome': nome.text.trim(),
              'relacao': rel.text.trim(),
              'telefone': numero,
              'disponibilidade': disp.text.trim(),
            };
            if (atual != null) {
              atual.addAll(campos);
            } else {
              estado.contatos.add({
                'id': estado.novoId('c', estado.contatos),
                ...campos,
                'janelas': <dynamic>[],
                'autoriza': <dynamic>[],
              });
            }
            estado.salvar();
            Navigator.of(c).pop();
          },
          child: const Text('Salvar'),
        ),
      ),
      if (atual != null) botaoRemover('Remover ${atual['nome']}?', () => estado.contatos.remove(atual)),
    ]);
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) => SafeArea(
      child: ListView(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 32),
        children: [
          const Entrada(
            child: Titulo('Substituição', 'Quem assume quando você precisar sair recebe tudo no WhatsApp.'),
          ),
          if (estado.demo)
            Padding(
              padding: const EdgeInsets.only(top: 14),
              child: Cartao(
                cor: Cor.mentaClara,
                borda: Cor.mentaClara,
                padding: 14,
                onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const WhatsappTela())),
                child: Row(
                  children: [
                    const Icon(Icons.chat_outlined, color: Cor.floresta),
                    const SizedBox(width: 10),
                    Expanded(
                      child: Text(
                        'Ver como o João recebe pelo WhatsApp',
                        style: sans(14, cor: Cor.floresta, peso: FontWeight.w600),
                      ),
                    ),
                    const Icon(Icons.chevron_right, color: Cor.floresta),
                  ],
                ),
              ),
            ),
          const SizedBox(height: 18),
          Entrada(
            ordem: 1,
            child: Container(
              padding: const EdgeInsets.all(22),
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(26),
                gradient: const LinearGradient(
                  colors: [Cor.floresta, Cor.florestaEscura],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Icon(Icons.handshake_outlined, color: Cor.menta, size: 30),
                  const SizedBox(height: 10),
                  Text('Precisa sair?', style: serif(30, cor: Cor.marfim)),
                  const SizedBox(height: 6),
                  Text(
                    'Escolha quem assume, o período e de quem vai cuidar. O guia sai pronto, com alergias, remédios e rotina.',
                    style: sans(13.5, cor: Cor.marfim.withValues(alpha: .85), altura: 1.45),
                  ),
                  const SizedBox(height: 16),
                  FilledButton.icon(
                    key: const Key('combinar'),
                    onPressed: () {
                      if (estado.contatos.isEmpty || estado.pessoas.isEmpty) {
                        return aviso(context, 'Cadastre uma pessoa cuidada e um contato primeiro.');
                      }
                      Navigator.of(context).push(MaterialPageRoute(builder: (_) => const NovaSubstituicao()));
                    },
                    style: FilledButton.styleFrom(backgroundColor: Cor.menta, foregroundColor: Cor.florestaEscura),
                    icon: const Icon(Icons.arrow_forward),
                    label: const Text('Combinar substituição'),
                  ),
                ],
              ),
            ),
          ),
          if (estado.substituicoes.isNotEmpty) const Rotulo('Combinadas'),
          for (final s in estado.substituicoes.reversed)
            Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Entrada(
                ordem: 2,
                child: Cartao(
                  onTap: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => GuiaTela(s))),
                  child: Row(
                    children: [
                      const Icon(Icons.chat_outlined, color: Cor.floresta),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              '${primeiro(s['contato_nome'] as String)} assume',
                              style: sans(15, peso: FontWeight.w600),
                            ),
                            Text(
                              '${diasNome[s['dia']]}, ${s['inicio']}–${s['fim']} · ${textos(s['pessoas']).map(nomePessoa).join(', ')}',
                              style: sans(12.5, cor: Cor.suave),
                            ),
                          ],
                        ),
                      ),
                      const Icon(Icons.chevron_right, color: Cor.suave),
                    ],
                  ),
                ),
              ),
            ),
          Rotulo('Seus contatos (${estado.contatos.length})'),
          for (final (k, c) in estado.contatos.indexed)
            Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Entrada(
                ordem: k + 3,
                child: Cartao(
                  padding: 14,
                  onTap: () => _contato(context, c),
                  child: Row(
                    children: [
                      CircleAvatar(
                        backgroundColor: Cor.mentaClara,
                        child: Text((c['nome'] as String).characters.first, style: serif(20, cor: Cor.floresta)),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(c['nome'] as String, style: sans(14.5, peso: FontWeight.w600)),
                            Text('${c['relacao']} · ${c['disponibilidade']}', style: sans(12.5, cor: Cor.suave)),
                          ],
                        ),
                      ),
                      const Icon(Icons.edit_outlined, size: 18, color: Cor.suave),
                    ],
                  ),
                ),
              ),
            ),
          const SizedBox(height: 4),
          OutlinedButton.icon(
            onPressed: () => _contato(context),
            icon: const Icon(Icons.person_add_alt),
            label: const Text('Adicionar contato'),
          ),
          const Apoio(),
        ],
      ),
    ),
  );
}

class NovaSubstituicao extends StatefulWidget {
  const NovaSubstituicao({super.key});

  @override
  State<NovaSubstituicao> createState() => _NovaSubstituicaoState();
}

class _NovaSubstituicaoState extends State<NovaSubstituicao> {
  late Map<String, dynamic> _contato = estado.contatos.first;
  String _dia = 'sab', _ini = '08:00', _fim = '18:00';
  late final Set<String> _pessoas = {for (final p in estado.pessoas) p['id'] as String};
  final _recado = TextEditingController();

  void _gerar() {
    if (_pessoas.isEmpty) return aviso(context, 'Escolha de quem vai cuidar.');
    if (minutos(_fim) <= minutos(_ini)) return aviso(context, 'O fim precisa ser depois do início.');
    final sub = <String, dynamic>{
      'id': estado.novoId('s', estado.substituicoes),
      'contato_id': _contato['id'],
      'contato_nome': _contato['nome'],
      'telefone': _contato['telefone'],
      'dia': _dia,
      'inicio': _ini,
      'fim': _fim,
      'pessoas': [
        for (final p in estado.pessoas)
          if (_pessoas.contains(p['id'])) p['id'],
      ],
      'observacao': _recado.text.trim(),
    };
    estado.substituicoes.add(sub);
    estado.salvar();
    Navigator.of(context).pushReplacement(MaterialPageRoute(builder: (_) => GuiaTela(sub)));
  }

  @override
  Widget build(BuildContext context) {
    final a = minutos(_ini), b = minutos(_fim);
    final n = estado
        .eventos(dia: _dia)
        .where(
          (e) =>
              _pessoas.contains(e['pessoa']) && minutos(e['inicio'] as String) < b && minutos(e['fim'] as String) > a,
        )
        .length;
    return Scaffold(
      appBar: AppBar(title: const Text('Combinar substituição')),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 4, 20, 32),
        children: [
          const Rotulo('1 · Quem assume'),
          for (final c in estado.contatos)
            Padding(
              padding: const EdgeInsets.only(bottom: 8),
              child: Cartao(
                padding: 14,
                borda: c == _contato ? Cor.floresta : null,
                cor: c == _contato ? Cor.mentaClara : Colors.white,
                onTap: () => setState(() => _contato = c),
                child: Row(
                  children: [
                    Icon(c == _contato ? Icons.radio_button_checked : Icons.radio_button_off, color: Cor.floresta),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(c['nome'] as String, style: sans(14.5, peso: FontWeight.w600)),
                          Text('${c['relacao']} · ${c['disponibilidade']}', style: sans(12.5, cor: Cor.suave)),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          const Rotulo('2 · Quando'),
          Wrap(
            spacing: 6,
            runSpacing: 6,
            children: [
              for (final d in dias)
                ChoiceChip(
                  label: Text(diasNome[d]!.substring(0, 3)),
                  selected: d == _dia,
                  showCheckmark: false,
                  onSelected: (_) => setState(() => _dia = d),
                ),
            ],
          ),
          const SizedBox(height: 12),
          Row(
            children: [
              Expanded(child: seletorHora('Das', _ini, (v) => setState(() => _ini = v))),
              const SizedBox(width: 10),
              Expanded(child: seletorHora('Até', _fim, (v) => setState(() => _fim = v))),
            ],
          ),
          const Rotulo('3 · De quem vai cuidar'),
          Wrap(
            spacing: 6,
            runSpacing: 6,
            children: [
              for (final p in estado.pessoas)
                FilterChip(
                  avatar: AvatarPessoa(p, tamanho: 22),
                  label: Text(p['nome'] as String),
                  selected: _pessoas.contains(p['id']),
                  showCheckmark: false,
                  onSelected: (v) => setState(() => v ? _pessoas.add(p['id'] as String) : _pessoas.remove(p['id'])),
                ),
            ],
          ),
          const Rotulo('4 · Recado (opcional)'),
          campo(_recado, 'Recado para quem assume', linhas: 2),
          const SizedBox(height: 16),
          AnimatedSwitcher(
            duration: const Duration(milliseconds: 250),
            child: Text(
              '$n ${n == 1 ? 'compromisso' : 'compromissos'} nesse período entram no guia.',
              key: ValueKey(n),
              textAlign: TextAlign.center,
              style: sans(13, cor: Cor.floresta, peso: FontWeight.w600),
            ),
          ),
          const SizedBox(height: 10),
          FilledButton.icon(
            key: const Key('gerar'),
            onPressed: _gerar,
            icon: const Icon(Icons.auto_awesome),
            label: const Text('Gerar guia'),
          ),
        ],
      ),
    );
  }
}

/// Prévia do WhatsApp: o guia é testado antes (quem assume pergunta o que falta) e o envio
/// só libera sem pergunta aberta e sem tarefa com criança não autorizada (regras na API).
class GuiaTela extends StatefulWidget {
  const GuiaTela(this.sub, {super.key});
  final Map<String, dynamic> sub;

  @override
  State<GuiaTela> createState() => _GuiaTelaState();
}

class _GuiaTelaState extends State<GuiaTela> {
  final _msgs = <(bool, String)>[];
  final _campo = TextEditingController();
  final _rolagem = ScrollController();
  String? _link;
  bool _digitando = true, _conversou = false;
  List<String> _impedimentos = [];
  bool _semAutorizacao = false;

  String get _nome => primeiro(widget.sub['contato_nome'] as String);

  List<Map> get _lacunas => ((widget.sub['lacunas'] as List?) ?? []).cast<Map>();

  int? get _aberta {
    for (final (i, l) in _lacunas.indexed) {
      if (((l['resposta'] as String?) ?? '').trim().isEmpty) return i;
    }
    return null;
  }

  @override
  void initState() {
    super.initState();
    _testar();
  }

  Future<void> _testar() async {
    try {
      final g = await Api.guia(widget.sub);
      _receber(g['texto'] as String);
      setState(() => _digitando = true);
      final r = await Api.testarGuia(widget.sub);
      _aplicar(r);
      final i = _aberta;
      if (i == null) return _fim(r);
      final n = _lacunas.length - i;
      _receber(
        'Antes de enviar, $_nome leu o guia e travaria em $n ${n == 1 ? 'ponto' : 'pontos'}. '
        'Responda abaixo; o envio só libera quando não sobrar pergunta.',
      );
      _receber(_lacunas[i]['pergunta'] as String, guia: false);
    } catch (_) {
      _receber(Api.offline);
    }
  }

  void _aplicar(Map<String, dynamic> r) {
    widget.sub
      ..clear()
      ..addAll((r['sub'] as Map).cast<String, dynamic>());
    _impedimentos = List<String>.from((r['impedimentos'] as List?) ?? const []);
    _semAutorizacao = r['sem_autorizacao'] == true;
    estado.salvar();
  }

  void _fim(Map<String, dynamic> r) {
    if (r['pronto'] == true) {
      _link = r['whatsapp'] as String?;
      _receber('Guia testado: nenhuma pergunta aberta. Pode enviar para $_nome.');
    } else {
      _receber(
        'Guia testado, mas o envio segue travado. Pelas regras, $_nome não pode assumir:\n'
        '${_impedimentos.map((x) => '• $x').join('\n')}',
      );
    }
  }

  void _receber(String t, {bool guia = true}) {
    if (!mounted) return;
    setState(() {
      _digitando = false;
      _msgs.add((guia, t));
    });
    _descer();
  }

  void _descer() => WidgetsBinding.instance.addPostFrameCallback((_) {
    if (_rolagem.hasClients) {
      _rolagem.animateTo(
        _rolagem.position.maxScrollExtent,
        duration: const Duration(milliseconds: 450),
        curve: Curves.easeOutCubic,
      );
    }
  });

  Future<void> _perguntar(String q) async {
    if (q.trim().isEmpty || _digitando) return;
    _campo.clear();
    final i = _aberta;
    if (i != null) {
      setState(() {
        _msgs.add((true, q.trim()));
        _digitando = true;
      });
      _descer();
      try {
        final r = await Api.responderLacuna(widget.sub, i, q.trim());
        _aplicar(r);
        final j = _aberta;
        j == null ? _fim(r) : _receber(_lacunas[j]['pergunta'] as String, guia: false);
      } catch (_) {
        _receber(Api.offline);
      }
      return;
    }
    _conversou = true;
    setState(() {
      _msgs.add((false, q.trim()));
      _digitando = true;
    });
    _descer();
    try {
      _receber(await Api.perguntar(widget.sub, q));
    } catch (_) {
      _receber(Api.offline);
    }
  }

  Widget _balao(bool guia, String texto) {
    final partes = texto.split('\n\n_Fonte:');
    return Entrada(
      child: Align(
        alignment: guia ? Alignment.centerRight : Alignment.centerLeft,
        child: Container(
          margin: const EdgeInsets.symmetric(vertical: 5),
          padding: const EdgeInsets.fromLTRB(14, 10, 14, 10),
          constraints: BoxConstraints(maxWidth: MediaQuery.of(context).size.width * .8),
          decoration: BoxDecoration(
            color: guia ? const Color(0xFFDCEFE1) : Colors.white,
            borderRadius: BorderRadius.only(
              topLeft: const Radius.circular(18),
              topRight: const Radius.circular(18),
              bottomLeft: Radius.circular(guia ? 18 : 4),
              bottomRight: Radius.circular(guia ? 4 : 18),
            ),
            boxShadow: [
              BoxShadow(color: Cor.floresta.withValues(alpha: .06), blurRadius: 10, offset: const Offset(0, 3)),
            ],
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                guia ? 'cuidAI · guia da ${primeiro(estado.cuidadora['nome'] as String)}' : _nome,
                style: sans(11.5, cor: Cor.floresta, peso: FontWeight.w700),
              ),
              const SizedBox(height: 4),
              SelectableText(partes.first, style: sans(14, altura: 1.45)),
              if (partes.length > 1)
                Padding(
                  padding: const EdgeInsets.only(top: 6),
                  child: Text(
                    'Fonte:${partes[1].replaceAll('_', '')}',
                    style: sans(11.5, cor: Cor.suave).copyWith(fontStyle: FontStyle.italic),
                  ),
                ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    const sugestoes = [
      'Quais as alergias?',
      'Que remédios eles tomam?',
      'O que o Léo come?',
      'Pode dar dipirona?',
      'E se ele tiver uma crise?',
      'Ele passou mal, e agora?',
    ];
    return Scaffold(
      backgroundColor: const Color(0xFFF1EFE7),
      appBar: AppBar(
        backgroundColor: Cor.floresta,
        foregroundColor: Cor.marfim,
        titleSpacing: 0,
        title: Row(
          children: [
            CircleAvatar(
              backgroundColor: Cor.menta,
              child: Text(_nome.characters.first, style: serif(20, cor: Cor.florestaEscura)),
            ),
            const SizedBox(width: 10),
            Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  widget.sub['contato_nome'] as String,
                  style: sans(16, cor: Cor.marfim, peso: FontWeight.w600),
                ),
                Text('Prévia do WhatsApp', style: sans(12, cor: Cor.menta)),
              ],
            ),
          ],
        ),
        actions: [
          IconButton(
            tooltip: 'Enviar pelo WhatsApp',
            onPressed: _link == null ? null : () => launchUrl(Uri.parse(_link!), mode: LaunchMode.externalApplication),
            icon: const Icon(Icons.send_rounded),
          ),
        ],
      ),
      body: Column(
        children: [
          Container(
            width: double.infinity,
            color: Cor.mentaClara,
            padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
            child: Text(
              _aberta != null
                  ? 'Teste do guia: responda o que $_nome perguntou. Sem resposta, o envio fica travado.'
                  : 'Pergunte como se fosse $_nome. As respostas vêm só do seu cadastro; o que não estiver lá vai para você.',
              style: sans(12.5, cor: Cor.floresta, altura: 1.4),
            ),
          ),
          if (_impedimentos.isNotEmpty)
            Container(
              key: Key(_semAutorizacao ? 'travado' : 'aviso'),
              width: double.infinity,
              color: _semAutorizacao ? const Color(0xFFFDECEA) : const Color(0xFFFFF4E0),
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
              child: Row(
                children: [
                  Icon(
                    _semAutorizacao ? Icons.block : Icons.info_outline,
                    color: _semAutorizacao ? const Color(0xFFB3261E) : const Color(0xFF8A5A00),
                    size: 20,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      '${_semAutorizacao ? 'Envio travado' : 'Atenção'}: ${_impedimentos.join('; ')}',
                      style: sans(
                        12.5,
                        cor: _semAutorizacao ? const Color(0xFFB3261E) : const Color(0xFF8A5A00),
                        altura: 1.4,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          Expanded(
            child: ListView(
              controller: _rolagem,
              padding: const EdgeInsets.all(14),
              children: [
                for (final (guia, t) in _msgs) _balao(guia, t),
                if (_link != null && !_conversou && !_digitando)
                  Padding(
                    padding: const EdgeInsets.symmetric(vertical: 8),
                    child: Entrada(
                      ordem: 2,
                      child: FilledButton.icon(
                        style: FilledButton.styleFrom(backgroundColor: const Color(0xFF1F8F4E)),
                        onPressed: () => launchUrl(Uri.parse(_link!), mode: LaunchMode.externalApplication),
                        icon: const Icon(Icons.send_rounded),
                        label: Text('Enviar para $_nome pelo WhatsApp'),
                      ),
                    ),
                  ),
                if (_digitando) const _Digitando(),
              ],
            ),
          ),
          SizedBox(
            height: 46,
            child: ListView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.symmetric(horizontal: 10),
              children: [
                for (final s in _aberta != null ? const ['Não se aplica'] : sugestoes)
                  Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 4),
                    child: ActionChip(
                      label: Text(s),
                      backgroundColor: Colors.white,
                      side: const BorderSide(color: Cor.linha),
                      onPressed: () => _perguntar(s),
                    ),
                  ),
              ],
            ),
          ),
          SafeArea(
            top: false,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(12, 6, 12, 10),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      key: const Key('pergunta'),
                      controller: _campo,
                      onSubmitted: _perguntar,
                      textInputAction: TextInputAction.send,
                      decoration: InputDecoration(
                        hintText: _aberta != null ? 'Responda a $_nome' : 'Mensagem',
                        border: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(99),
                          borderSide: BorderSide.none,
                        ),
                        enabledBorder: OutlineInputBorder(
                          borderRadius: BorderRadius.circular(99),
                          borderSide: BorderSide.none,
                        ),
                      ),
                    ),
                  ),
                  const SizedBox(width: 8),
                  IconButton.filled(
                    style: IconButton.styleFrom(backgroundColor: Cor.floresta, minimumSize: const Size(50, 50)),
                    onPressed: () => _perguntar(_campo.text),
                    icon: const Icon(Icons.send_rounded, color: Cor.marfim),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Digitando extends StatefulWidget {
  const _Digitando();

  @override
  State<_Digitando> createState() => _DigitandoState();
}

class _DigitandoState extends State<_Digitando> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 900))..repeat();

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Align(
    alignment: Alignment.centerRight,
    child: Container(
      margin: const EdgeInsets.symmetric(vertical: 6),
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      decoration: BoxDecoration(color: const Color(0xFFDCEFE1), borderRadius: BorderRadius.circular(18)),
      child: AnimatedBuilder(
        animation: _c,
        builder: (_, _) => Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            for (var i = 0; i < 3; i++)
              Container(
                margin: const EdgeInsets.symmetric(horizontal: 2),
                width: 7,
                height: 7,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: Cor.floresta.withValues(alpha: .3 + .7 * (((_c.value * 3 - i) % 3) < 1 ? 1 : 0)),
                ),
              ),
          ],
        ),
      ),
    ),
  );
}
