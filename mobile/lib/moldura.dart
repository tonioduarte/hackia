import 'package:material_ui/material_ui.dart';

import 'tema.dart';

/// Em telas largas (computador, projetor), mostra o app dentro de um celular em vez de esticar.
class Moldura extends StatelessWidget {
  const Moldura({super.key, required this.child});
  final Widget child;

  static const _tela = Size(390, 844);
  static const _borda = 12.0;

  @override
  Widget build(BuildContext context) {
    final mq = MediaQuery.of(context);
    if (mq.size.width < 600) return child;
    final escala = ((mq.size.height - 48) / (_tela.height + 2 * _borda)).clamp(.5, 1.0);
    final celular = Container(
      width: _tela.width + 2 * _borda,
      height: _tela.height + 2 * _borda,
      padding: const EdgeInsets.all(_borda),
      decoration: BoxDecoration(
        color: const Color(0xFF14201A),
        borderRadius: BorderRadius.circular(58),
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: .35), blurRadius: 60, offset: const Offset(0, 30))],
      ),
      child: ClipRRect(
        borderRadius: BorderRadius.circular(46),
        child: MediaQuery(
          data: mq.copyWith(
            size: _tela,
            padding: const EdgeInsets.only(top: 44, bottom: 20),
            viewPadding: const EdgeInsets.only(top: 44, bottom: 20),
          ),
          child: Material(
            color: Cor.marfim,
            child: Stack(
              children: [
                Positioned.fill(child: child),
                const Positioned(top: 0, left: 0, right: 0, height: 44, child: IgnorePointer(child: _BarraStatus())),
                Positioned(
                  bottom: 7,
                  left: 0,
                  right: 0,
                  child: IgnorePointer(
                    child: Center(
                      child: Container(
                        width: 130,
                        height: 5,
                        decoration: BoxDecoration(
                          color: Cor.tinta.withValues(alpha: .8),
                          borderRadius: BorderRadius.circular(9),
                        ),
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
    return Material(
      color: Cor.florestaEscura,
      child: Stack(
        children: [
          Positioned(top: -160, left: -120, child: _bolha(460, .10)),
          Positioned(bottom: -200, right: -140, child: _bolha(560, .08)),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              if (mq.size.width >= 1100)
                Padding(
                  padding: const EdgeInsets.only(right: 80),
                  child: SizedBox(
                    width: 340,
                    child: Column(
                      mainAxisSize: MainAxisSize.min,
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text.rich(
                          TextSpan(
                            children: [
                              TextSpan(
                                text: 'cuid',
                                style: serif(64, cor: Cor.marfim),
                              ),
                              TextSpan(
                                text: 'AI',
                                style: serif(64, cor: Cor.menta),
                              ),
                            ],
                          ),
                        ),
                        const SizedBox(height: 12),
                        Text(
                          'Tudo sobre quem você cuida, em um só lugar. E alguém pronto para assumir quando você precisar sair.',
                          style: sans(16, cor: Cor.marfim.withValues(alpha: .8), altura: 1.5),
                        ),
                        const SizedBox(height: 22),
                        Text(
                          'Protótipo do app · Hack IA Brasil',
                          style: sans(13, cor: Cor.menta, peso: FontWeight.w600),
                        ),
                      ],
                    ),
                  ),
                ),
              Center(
                child: Transform.scale(scale: escala, child: celular),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _bolha(double t, double a) => Container(
    width: t,
    height: t,
    decoration: BoxDecoration(
      shape: BoxShape.circle,
      color: Cor.menta.withValues(alpha: a),
    ),
  );
}

class _BarraStatus extends StatelessWidget {
  const _BarraStatus();

  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 30),
    child: Row(
      children: [
        Text('9:41', style: sans(15, peso: FontWeight.w600)),
        const Spacer(),
        Container(
          width: 110,
          height: 30,
          decoration: BoxDecoration(color: Colors.black, borderRadius: BorderRadius.circular(20)),
        ),
        const Spacer(),
        const Icon(Icons.signal_cellular_alt, size: 17, color: Cor.tinta),
        const SizedBox(width: 4),
        const Icon(Icons.wifi, size: 17, color: Cor.tinta),
        const SizedBox(width: 4),
        const Icon(Icons.battery_full, size: 18, color: Cor.tinta),
      ],
    ),
  );
}
