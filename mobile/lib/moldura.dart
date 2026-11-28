import 'package:material_ui/material_ui.dart';

import 'tema.dart';

/// Em telas largas (computador, projetor), mostra o app numa coluna de celular centralizada em vez de esticar.
class Moldura extends StatelessWidget {
  const Moldura({super.key, required this.child});
  final Widget child;

  static const _largura = 400.0;

  @override
  Widget build(BuildContext context) {
    final mq = MediaQuery.of(context);
    if (mq.size.width < 600) return child;
    final escala = (mq.size.height / 660).clamp(1.0, 1.4);
    final tela = Size(_largura, mq.size.height / escala);
    return Material(
      color: Cor.marfim,
      child: Center(
        child: SizedBox(
          width: _largura * escala,
          height: mq.size.height,
          child: FittedBox(
            child: SizedBox.fromSize(
              size: tela,
              child: MediaQuery(
                data: mq.copyWith(size: tela, padding: EdgeInsets.zero, viewPadding: EdgeInsets.zero),
                child: ClipRect(child: child),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
