import 'dart:math';

import 'package:material_ui/material_ui.dart';

import 'estado.dart';
import 'tema.dart';

Color corHex(String? hex, [Color padrao = Cor.floresta]) =>
    hex == null ? padrao : Color(int.parse(hex.substring(1), radix: 16) | 0xFF000000);

/// Entrada escalonada: cada bloco aparece com fade e sobe um pouco, em sequência.
class Entrada extends StatelessWidget {
  const Entrada({super.key, required this.child, this.ordem = 0});
  final Widget child;
  final int ordem;

  @override
  Widget build(BuildContext context) {
    if (MediaQuery.of(context).disableAnimations) return child;
    final atraso = min(ordem, 8) * 70;
    final total = 480 + atraso;
    return TweenAnimationBuilder<double>(
      tween: Tween(begin: 0, end: 1),
      duration: Duration(milliseconds: total),
      curve: Interval(atraso / total, 1, curve: Curves.easeOutCubic),
      child: child,
      builder: (_, v, c) => Opacity(
        opacity: v,
        child: Transform.translate(offset: Offset(0, 18 * (1 - v)), child: c),
      ),
    );
  }
}

/// Flutuação suave contínua (ilustrações e destaques).
class Flutua extends StatefulWidget {
  const Flutua({super.key, required this.child, this.altura = 8, this.segundos = 4});
  final Widget child;
  final double altura;
  final int segundos;

  @override
  State<Flutua> createState() => _FlutuaState();
}

class _FlutuaState extends State<Flutua> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(
    vsync: this,
    duration: Duration(seconds: widget.segundos),
  )..repeat(reverse: true);

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (MediaQuery.of(context).disableAnimations) return widget.child;
    return AnimatedBuilder(
      animation: _c,
      child: widget.child,
      builder: (_, c) =>
          Transform.translate(offset: Offset(0, -widget.altura * Curves.easeInOut.transform(_c.value)), child: c),
    );
  }
}

/// Cartão branco arredondado que afunda levemente ao toque.
class Cartao extends StatefulWidget {
  const Cartao({super.key, required this.child, this.onTap, this.cor = Colors.white, this.padding = 18, this.borda});
  final Widget child;
  final VoidCallback? onTap;
  final Color cor;
  final double padding;
  final Color? borda;

  @override
  State<Cartao> createState() => _CartaoState();
}

class _CartaoState extends State<Cartao> {
  bool _apertado = false;

  @override
  Widget build(BuildContext context) {
    final raio = BorderRadius.circular(22);
    return AnimatedScale(
      scale: _apertado ? .97 : 1,
      duration: const Duration(milliseconds: 160),
      curve: Curves.easeOut,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 250),
        decoration: BoxDecoration(
          color: widget.cor,
          borderRadius: raio,
          border: Border.all(color: widget.borda ?? Cor.linha.withValues(alpha: .7)),
          boxShadow: [
            BoxShadow(color: Cor.floresta.withValues(alpha: .06), blurRadius: 18, offset: const Offset(0, 6)),
          ],
        ),
        child: Material(
          color: Colors.transparent,
          borderRadius: raio,
          child: InkWell(
            borderRadius: raio,
            onTap: widget.onTap,
            onHighlightChanged: widget.onTap == null ? null : (v) => setState(() => _apertado = v),
            splashColor: Cor.menta.withValues(alpha: .25),
            highlightColor: Colors.transparent,
            child: Padding(padding: EdgeInsets.all(widget.padding), child: widget.child),
          ),
        ),
      ),
    );
  }
}

class Rotulo extends StatelessWidget {
  const Rotulo(this.texto, {super.key, this.cor = Cor.suave});
  final String texto;
  final Color cor;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 26, bottom: 12),
    child: Text(
      texto.toUpperCase(),
      style: sans(11.5, cor: cor, peso: FontWeight.w600).copyWith(letterSpacing: 1.6),
    ),
  );
}

class Marca extends StatelessWidget {
  const Marca({super.key, this.tamanho = 28, this.claro = false});
  final double tamanho;
  final bool claro;

  @override
  Widget build(BuildContext context) => Row(
    mainAxisSize: MainAxisSize.min,
    children: [
      Opacity(
        opacity: .9,
        child: Image.asset('assets/logo.png', width: tamanho * 1.05, height: tamanho * 1.05),
      ),
      SizedBox(width: tamanho * .28),
      _nome(),
    ],
  );

  Widget _nome() => Text.rich(
    TextSpan(
      children: [
        TextSpan(
          text: 'cuid',
          style: serif(tamanho, cor: claro ? Cor.marfim : Cor.tinta),
        ),
        TextSpan(
          text: 'AI',
          style: serif(tamanho, cor: claro ? Cor.menta : Cor.floresta, peso: FontWeight.w700),
        ),
      ],
    ),
  );
}

class Titulo extends StatelessWidget {
  const Titulo(this.titulo, this.sub, {super.key, this.acao});
  final String titulo, sub;
  final Widget? acao;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 8, bottom: 4),
    child: Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(titulo, style: serif(34)),
              const SizedBox(height: 6),
              Text(sub, style: sans(14.5, cor: Cor.suave, altura: 1.4)),
            ],
          ),
        ),
        ?acao,
      ],
    ),
  );
}

class Etiqueta extends StatelessWidget {
  const Etiqueta(this.texto, {super.key, this.alerta = false, this.fundo, this.cor});
  final String texto;
  final bool alerta;
  final Color? fundo, cor;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
    decoration: BoxDecoration(
      color: fundo ?? (alerta ? Cor.alertaFundo : Cor.mentaClara),
      borderRadius: BorderRadius.circular(99),
    ),
    child: Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        if (alerta) ...[const Icon(Icons.warning_amber_rounded, size: 14, color: Cor.alerta), const SizedBox(width: 4)],
        Flexible(
          child: Text(
            texto,
            style: sans(
              12.5,
              cor: cor ?? (alerta ? Cor.alerta : Cor.tinta),
              peso: alerta ? FontWeight.w600 : FontWeight.w500,
            ),
          ),
        ),
      ],
    ),
  );
}

class AvatarPessoa extends StatelessWidget {
  const AvatarPessoa(this.p, {super.key, this.tamanho = 44});
  final Map<String, dynamic> p;
  final double tamanho;

  @override
  Widget build(BuildContext context) => Hero(
    tag: 'avatar_${p['id']}',
    child: Container(
      width: tamanho,
      height: tamanho,
      alignment: Alignment.center,
      decoration: BoxDecoration(color: corHex(p['cor'] as String?), shape: BoxShape.circle),
      child: Text(
        (p['nome'] as String).characters.first,
        style: serif(tamanho * .5, cor: corHex(p['texto'] as String?, Cor.marfim), peso: FontWeight.w700),
      ),
    ),
  );
}

class Apoio extends StatelessWidget {
  const Apoio({super.key});

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(top: 24, bottom: 8),
    child: Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(color: Cor.mentaClara, borderRadius: BorderRadius.circular(22)),
      child: Row(
        children: [
          const Icon(Icons.spa_outlined, color: Cor.floresta),
          const SizedBox(width: 14),
          Expanded(
            child: Text(
              'Você não precisa passar por isso sozinha. CVV 188 (24 h) · SAMU 192 · UBS ou CRAS do seu bairro.\nDados fictícios. Não é orientação médica.',
              style: sans(12.5, cor: Cor.floresta, altura: 1.45),
            ),
          ),
        ],
      ),
    ),
  );
}

class Vazio extends StatelessWidget {
  const Vazio(this.icone, this.texto, {super.key});
  final IconData icone;
  final String texto;

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(vertical: 36),
    child: Column(
      children: [
        Icon(icone, size: 40, color: Cor.pedra),
        const SizedBox(height: 10),
        Text(
          texto,
          textAlign: TextAlign.center,
          style: sans(14, cor: Cor.suave, altura: 1.4),
        ),
      ],
    ),
  );
}

void aviso(BuildContext context, String texto) {
  ScaffoldMessenger.of(context)
    ..hideCurrentSnackBar()
    ..showSnackBar(SnackBar(content: Text(texto)));
}

/// Folha inferior padrão para formulários.
Future<T?> folha<T>(BuildContext context, String titulo, List<Widget> campos) => showModalBottomSheet<T>(
  context: context,
  isScrollControlled: true,
  builder: (c) => Padding(
    padding: EdgeInsets.fromLTRB(22, 0, 22, MediaQuery.of(c).viewInsets.bottom + 24),
    child: SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(titulo, style: serif(28)),
          const SizedBox(height: 16),
          for (final w in campos) Padding(padding: const EdgeInsets.only(bottom: 12), child: w),
        ],
      ),
    ),
  ),
);

Widget campo(TextEditingController c, String rotulo, {String? dica, TextInputType? teclado, int linhas = 1}) =>
    TextField(
      controller: c,
      keyboardType: teclado,
      maxLines: linhas,
      decoration: InputDecoration(labelText: rotulo, hintText: dica),
    );

List<String> separar(String t) => t.split(',').map((x) => x.trim()).where((x) => x.isNotEmpty).toList();

String nomePessoa(String? id) => estado.pessoa(id)?['nome'] as String? ?? '';

Future<bool> confirmar(BuildContext context, String titulo, [String texto = '']) async =>
    await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        backgroundColor: Cor.marfim,
        title: Text(titulo, style: serif(24)),
        content: texto.isEmpty ? null : Text(texto),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c, false), child: const Text('Cancelar')),
          FilledButton(
            style: FilledButton.styleFrom(backgroundColor: Cor.alerta),
            onPressed: () => Navigator.pop(c, true),
            child: const Text('Remover'),
          ),
        ],
      ),
    ) ==
    true;

/// Botão "Remover" das folhas de edição: confirma, executa e fecha a folha.
Widget botaoRemover(String titulo, VoidCallback remover) => Builder(
  builder: (c) => TextButton.icon(
    style: TextButton.styleFrom(foregroundColor: Cor.alerta),
    onPressed: () async {
      if (!await confirmar(c, titulo)) return;
      remover();
      estado.salvar();
      if (c.mounted) Navigator.of(c).pop();
    },
    icon: const Icon(Icons.delete_outline),
    label: const Text('Remover'),
  ),
);

List<String> linhas(String t) => t.split('\n').map((x) => x.trim()).where((x) => x.isNotEmpty).toList();
