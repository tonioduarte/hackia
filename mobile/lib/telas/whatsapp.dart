import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../estado.dart';
import '../tema.dart';

/// Simulação do WhatsApp do João conversando com o bot do cuidAI (só na demonstração).
/// Quem apresenta toca nas respostas prontas; cada "Sim, fiz" marca a tarefa e a Marina vê na hora.

class _Wa {
  static const topo = Color(0xFF008069);
  static const fundo = Color(0xFFEFEAE2);
  static const minha = Color(0xFFD9FDD3);
  static const verde = Color(0xFF25D366);
  static const azul = Color(0xFF53BDEB);
  static const cinza = Color(0xFF667781);
}

class _Msg {
  _Msg(this.texto, {this.minha = false, required this.hora, this.doc = false, this.aviso = false});
  final String texto;
  final bool minha;
  final String hora;
  final bool doc;
  final bool aviso;
}

class WhatsappTela extends StatefulWidget {
  const WhatsappTela({super.key});

  @override
  State<WhatsappTela> createState() => _WhatsappTelaState();
}

class _WhatsappTelaState extends State<WhatsappTela> {
  final _msgs = <_Msg>[];
  final _rolagem = ScrollController();
  var _opcoes = <String>[];
  var _digitando = false;
  var _passo = -1; // -1: boas-vindas; 0..n-1: tarefa atual; n: fim
  var _perguntou = false;
  var _vivo = true;

  String get _hora => _passo < 0
      ? '07:00'
      : _passo >= escalaJoao.length
      ? '17:20'
      : escalaJoao[_passo]['hora']!;

  @override
  void initState() {
    super.initState();
    _comecar();
  }

  @override
  void dispose() {
    _vivo = false;
    _rolagem.dispose();
    super.dispose();
  }

  void _comecar() {
    estado.reiniciarEscala();
    _msgs.clear();
    _passo = -1;
    _perguntou = false;
    final escala = escalaJoao.map((t) => '• ${t['hora']} ${t['titulo']}').join('\n');
    _bot(
      [
        'Oi, João! 👋 Aqui é o cuidAI, em nome da *Marina*.\nNesta quinta você cuida do *José*. Sua escala:\n$escala\n\n'
            'Vou te avisar na hora de cada tarefa e perguntar se deu certo. A Marina acompanha de longe.',
        '📄 Ficha do José: cuidados, contatos e rotina',
      ],
      ['Oi! Pode deixar comigo 👍'],
      doc: 1,
    );
  }

  /// Bot "digitando" e mandando as mensagens uma a uma; [doc] marca qual é um arquivo.
  Future<void> _bot(List<String> textos, List<String> opcoes, {int doc = -1}) async {
    setState(() => _opcoes = []);
    for (final (i, t) in textos.indexed) {
      setState(() => _digitando = true);
      _rolar();
      await Future.delayed(Duration(milliseconds: 500 + (t.length * 6).clamp(0, 900)));
      if (!_vivo) return;
      setState(() {
        _digitando = false;
        _msgs.add(_Msg(t, hora: _hora, doc: i == doc));
      });
      _rolar();
    }
    setState(() => _opcoes = opcoes);
    _rolar();
  }

  void _rolar() => WidgetsBinding.instance.addPostFrameCallback((_) {
    if (_rolagem.hasClients) {
      _rolagem.animateTo(
        _rolagem.position.maxScrollExtent,
        duration: const Duration(milliseconds: 350),
        curve: Curves.easeOutCubic,
      );
    }
  });

  void _tarefa() {
    final t = escalaJoao[_passo];
    _perguntou = false;
    setState(() => _msgs.add(_Msg(t['hora']!, hora: t['hora']!, aviso: true)));
    _bot([
      '⏰ *${t['hora']} · ${t['titulo']}*\n${t['detalhe']}',
      'Quando terminar, me conta: você conseguiu ${t['titulo']![0].toLowerCase()}${t['titulo']!.substring(1)}?',
    ], _opcoesTarefa());
  }

  List<String> _opcoesTarefa() => [
    'Sim, fiz ✅',
    'Não consegui',
    if (!_perguntou && escalaJoao[_passo]['pergunta'] != null) escalaJoao[_passo]['pergunta']!,
  ];

  Future<void> _responder(String texto) async {
    setState(() {
      _msgs.add(_Msg(texto, minha: true, hora: _hora));
      _opcoes = [];
    });
    _rolar();
    await Future.delayed(const Duration(milliseconds: 350));
    if (!_vivo) return;
    if (_passo < 0) {
      _passo = 0;
      return _tarefa();
    }
    if (_passo >= escalaJoao.length) return _comecar();
    final t = escalaJoao[_passo];
    if (texto == t['pergunta']) {
      _perguntou = true;
      return _bot(['${t['resposta']}'], _opcoesTarefa());
    }
    final feito = texto.startsWith('Sim');
    estado.marcarEscala(_passo, feito ? 'feito' : 'nao');
    await _bot([
      feito ? 'Anotado ✅ A Marina já está vendo.' : 'Tudo bem, já avisei a Marina. Ela vai resolver essa.',
    ], []);
    if (!_vivo) return;
    _passo++;
    if (_passo < escalaJoao.length) return _tarefa();
    final feitas = estado.escala.where((s) => s == 'feito').length;
    _bot(
      [
        'Pronto, João! $feitas de ${escalaJoao.length} tarefas feitas hoje. 💚\nA Marina já recebeu o resumo. Obrigado por cuidar do José!',
      ],
      ['Recomeçar a demonstração'],
    );
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    backgroundColor: _Wa.fundo,
    appBar: AppBar(
      backgroundColor: _Wa.topo,
      foregroundColor: Colors.white,
      titleSpacing: 0,
      leadingWidth: 40,
      title: Row(
        children: [
          CircleAvatar(
            radius: 19,
            backgroundColor: Colors.white,
            child: Padding(padding: const EdgeInsets.all(5), child: Image.asset('assets/logo.png')),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(
                  children: [
                    Text(
                      'cuidAI',
                      style: sans(16.5, cor: Colors.white, peso: FontWeight.w600),
                    ),
                    const SizedBox(width: 4),
                    const Icon(Icons.verified, size: 16, color: _Wa.verde),
                  ],
                ),
                AnimatedSwitcher(
                  duration: const Duration(milliseconds: 200),
                  child: Text(
                    _digitando ? 'digitando…' : 'Conta comercial · bot oficial',
                    key: ValueKey(_digitando),
                    style: sans(12, cor: Colors.white.withValues(alpha: .85)),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
      actions: [
        IconButton(
          tooltip: 'O que a Marina vê',
          onPressed: () => verPainel(context),
          icon: const Icon(Icons.visibility_outlined),
        ),
        IconButton(tooltip: 'Recomeçar', onPressed: () => setState(_comecar), icon: const Icon(Icons.refresh)),
      ],
    ),
    body: Column(
      children: [
        Expanded(
          child: ListView(
            controller: _rolagem,
            padding: const EdgeInsets.fromLTRB(10, 10, 10, 6),
            children: [
              _selo('Simulação do WhatsApp do João · quinta'),
              _selo('🔒 As mensagens vêm só do cuidAI, em nome da Marina.', claro: true),
              for (final m in _msgs) m.aviso ? _selo(m.texto) : _Balao(m),
              if (_digitando) const _Digitando(),
            ],
          ),
        ),
        _Andamento(onTap: () => verPainel(context)),
        AnimatedSize(
          duration: const Duration(milliseconds: 250),
          curve: Curves.easeOutCubic,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(10, 6, 10, 4),
            child: Wrap(
              spacing: 8,
              runSpacing: 8,
              alignment: WrapAlignment.end,
              children: [
                for (final o in _opcoes)
                  ActionChip(
                    label: Text(
                      o,
                      style: sans(13.5, cor: _Wa.topo, peso: FontWeight.w600),
                    ),
                    backgroundColor: Colors.white,
                    side: BorderSide.none,
                    elevation: 1,
                    shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(20)),
                    onPressed: () => _responder(o),
                  ),
              ],
            ),
          ),
        ),
        _barra(),
      ],
    ),
  );

  Widget _selo(String texto, {bool claro = false}) => Center(
    child: Container(
      margin: const EdgeInsets.symmetric(vertical: 6),
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 5),
      decoration: BoxDecoration(
        color: claro ? const Color(0xFFFFF5C4) : Colors.white,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Text(
        texto,
        textAlign: TextAlign.center,
        style: sans(12, cor: _Wa.cinza),
      ),
    ),
  );

  Widget _barra() => SafeArea(
    top: false,
    child: Padding(
      padding: const EdgeInsets.fromLTRB(8, 4, 8, 8),
      child: Row(
        children: [
          Expanded(
            child: Container(
              height: 46,
              padding: const EdgeInsets.symmetric(horizontal: 14),
              decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(24)),
              child: Row(
                children: [
                  const Icon(Icons.emoji_emotions_outlined, color: _Wa.cinza),
                  const SizedBox(width: 10),
                  Expanded(
                    child: Text(
                      _opcoes.isEmpty ? 'Mensagem' : 'Toque numa resposta acima',
                      style: sans(15, cor: _Wa.cinza),
                    ),
                  ),
                  const Icon(Icons.attach_file, color: _Wa.cinza),
                ],
              ),
            ),
          ),
          const SizedBox(width: 6),
          const CircleAvatar(
            radius: 23,
            backgroundColor: _Wa.topo,
            child: Icon(Icons.mic, color: Colors.white),
          ),
        ],
      ),
    ),
  );
}

class _Balao extends StatelessWidget {
  const _Balao(this.m);
  final _Msg m;

  @override
  Widget build(BuildContext context) => TweenAnimationBuilder<double>(
    tween: Tween(begin: 0, end: 1),
    duration: const Duration(milliseconds: 260),
    curve: Curves.easeOutCubic,
    builder: (_, v, c) => Opacity(
      opacity: v,
      child: Transform.translate(offset: Offset(0, 8 * (1 - v)), child: c),
    ),
    child: Align(
      alignment: m.minha ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        constraints: BoxConstraints(maxWidth: MediaQuery.sizeOf(context).width * .8),
        margin: const EdgeInsets.symmetric(vertical: 3),
        padding: const EdgeInsets.fromLTRB(10, 7, 10, 5),
        decoration: BoxDecoration(
          color: m.minha ? _Wa.minha : Colors.white,
          borderRadius: BorderRadius.only(
            topLeft: Radius.circular(m.minha ? 10 : 2),
            topRight: Radius.circular(m.minha ? 2 : 10),
            bottomLeft: const Radius.circular(10),
            bottomRight: const Radius.circular(10),
          ),
          boxShadow: const [BoxShadow(color: Color(0x14000000), blurRadius: 1, offset: Offset(0, 1))],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            if (m.doc)
              Container(
                width: double.infinity,
                padding: const EdgeInsets.all(10),
                margin: const EdgeInsets.only(bottom: 4),
                decoration: BoxDecoration(color: const Color(0xFFF5F6F6), borderRadius: BorderRadius.circular(8)),
                child: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.picture_as_pdf, color: Color(0xFFD9534F), size: 30),
                    const SizedBox(width: 8),
                    Flexible(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Ficha_do_Jose.pdf', style: sans(13.5, peso: FontWeight.w600)),
                          Text('2 páginas · PDF', style: sans(11.5, cor: _Wa.cinza)),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            Align(alignment: Alignment.centerLeft, child: _texto(m.texto)),
            const SizedBox(height: 2),
            Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(m.hora, style: sans(11, cor: _Wa.cinza)),
                if (m.minha) ...[const SizedBox(width: 3), const Icon(Icons.done_all, size: 16, color: _Wa.azul)],
              ],
            ),
          ],
        ),
      ),
    ),
  );

  /// Negrito no estilo do WhatsApp: *texto*.
  Widget _texto(String t) {
    final partes = t.split('*');
    return Text.rich(
      TextSpan(
        children: [
          for (final (i, p) in partes.indexed)
            TextSpan(
              text: p,
              style: i.isOdd ? const TextStyle(fontWeight: FontWeight.w700) : null,
            ),
        ],
      ),
      style: sans(14.5, altura: 1.35),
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
    alignment: Alignment.centerLeft,
    child: Container(
      margin: const EdgeInsets.symmetric(vertical: 3),
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      decoration: BoxDecoration(color: Colors.white, borderRadius: BorderRadius.circular(10)),
      child: AnimatedBuilder(
        animation: _c,
        builder: (_, _) => Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            for (var i = 0; i < 3; i++)
              Container(
                width: 7,
                height: 7,
                margin: const EdgeInsets.symmetric(horizontal: 2),
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: _Wa.cinza.withValues(alpha: ((_c.value * 3 - i) % 3) < 1 ? .9 : .3),
                ),
              ),
          ],
        ),
      ),
    ),
  );
}

/// Faixa "a Marina vê": quantas tarefas o João já marcou.
class _Andamento extends StatelessWidget {
  const _Andamento({required this.onTap});
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (_, _) {
      final feitas = estado.escala.where((s) => s == 'feito').length;
      return GestureDetector(
        onTap: onTap,
        child: Container(
          margin: const EdgeInsets.fromLTRB(10, 0, 10, 0),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
          decoration: BoxDecoration(color: Cor.floresta, borderRadius: BorderRadius.circular(14)),
          child: Row(
            children: [
              const Icon(Icons.visibility_outlined, color: Cor.menta, size: 18),
              const SizedBox(width: 8),
              Expanded(
                child: Text(
                  'A Marina vê: $feitas de ${escalaJoao.length} feitas',
                  style: sans(13, cor: Cor.marfim, peso: FontWeight.w600),
                ),
              ),
              Text(
                'ver',
                style: sans(12.5, cor: Cor.menta, peso: FontWeight.w600),
              ),
            ],
          ),
        ),
      );
    },
  );
}

void verPainel(BuildContext context) => showModalBottomSheet<void>(
  context: context,
  backgroundColor: Cor.marfim,
  showDragHandle: true,
  builder: (_) => const Padding(padding: EdgeInsets.fromLTRB(20, 0, 20, 24), child: PainelEscala()),
);

/// O que a Marina vê de longe: a escala do João sendo marcada na hora.
class PainelEscala extends StatelessWidget {
  const PainelEscala({super.key, this.compacto = false});
  final bool compacto;

  static const _icone = {'pendente': Icons.schedule, 'feito': Icons.check_circle, 'nao': Icons.error_outline};

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (_, _) {
      final feitas = estado.escala.where((s) => s == 'feito').length;
      return Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (!compacto) ...[
            Text('João está com o José', style: serif(26)),
            Text('Quinta · você acompanha de longe', style: sans(13, cor: Cor.suave)),
            const SizedBox(height: 12),
          ],
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: TweenAnimationBuilder<double>(
              tween: Tween(end: feitas / escalaJoao.length),
              duration: const Duration(milliseconds: 600),
              curve: Curves.easeOutCubic,
              builder: (_, v, _) =>
                  LinearProgressIndicator(value: v, minHeight: 8, backgroundColor: Cor.mentaClara, color: Cor.floresta),
            ),
          ),
          const SizedBox(height: 6),
          Text('$feitas de ${escalaJoao.length} tarefas feitas', style: sans(12.5, cor: Cor.suave)),
          const SizedBox(height: 6),
          for (final (i, t) in escalaJoao.indexed)
            Padding(
              padding: const EdgeInsets.symmetric(vertical: 5),
              child: Row(
                children: [
                  AnimatedSwitcher(
                    duration: const Duration(milliseconds: 350),
                    transitionBuilder: (c, a) => ScaleTransition(scale: a, child: c),
                    child: Icon(
                      _icone[estado.escala[i]],
                      key: ValueKey(estado.escala[i]),
                      size: 20,
                      color: switch (estado.escala[i]) {
                        'feito' => Cor.floresta,
                        'nao' => Cor.alerta,
                        _ => Cor.pedra,
                      },
                    ),
                  ),
                  const SizedBox(width: 10),
                  SizedBox(
                    width: 44,
                    child: Text(t['hora']!, style: sans(13, cor: Cor.suave)),
                  ),
                  Expanded(
                    child: Text(
                      t['titulo']!,
                      style: sans(
                        13.5,
                        peso: estado.escala[i] == 'feito' ? FontWeight.w600 : FontWeight.w400,
                        cor: estado.escala[i] == 'pendente' ? Cor.suave : Cor.tinta,
                      ),
                    ),
                  ),
                  if (estado.escala[i] == 'nao') Text('voltou p/ você', style: sans(11.5, cor: Cor.alerta)),
                ],
              ),
            ),
        ],
      );
    },
  );
}
