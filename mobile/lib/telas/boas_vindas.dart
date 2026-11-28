import 'package:material_ui/material_ui.dart';

import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';
import 'acesso.dart';

class BoasVindas extends StatefulWidget {
  const BoasVindas({super.key});

  @override
  State<BoasVindas> createState() => _BoasVindasState();
}

class _BoasVindasState extends State<BoasVindas> {
  final _pagina = PageController();
  int _i = 0;

  static const _slides = [
    (
      'Tudo sobre quem você cuida,',
      'em um só lugar.',
      'Fichas completas com condições, alergias, remédios e o jeito de cada um. Sem caderno, sem print perdido.',
    ),
    (
      'Conte a rotina',
      'com a sua voz.',
      'Fale como num áudio de WhatsApp. A IA transforma o relato em horários na rotina.',
    ),
    (
      'Precisa sair?',
      'Alguém assume.',
      'Quem fica recebe um guia completo no WhatsApp e tira dúvidas na hora, só com o que você cadastrou.',
    ),
  ];

  @override
  void dispose() {
    _pagina.dispose();
    super.dispose();
  }

  void _acesso(bool criar) => Navigator.of(context).push(MaterialPageRoute(builder: (_) => Acesso(criar: criar)));

  Widget _visual(int i) => switch (i) {
    0 => Flutua(child: Image.asset('assets/cuidado.png', height: 260)),
    1 => const _VisualVoz(),
    _ => const _VisualWhats(),
  };

  @override
  Widget build(BuildContext context) => Scaffold(
    body: Stack(
      children: [
        const _Manchas(),
        SafeArea(
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(22, 8, 10, 0),
                child: Row(
                  children: [
                    const Marca(),
                    const Spacer(),
                    TextButton(onPressed: () => _acesso(false), child: const Text('Entrar')),
                  ],
                ),
              ),
              Expanded(
                child: PageView.builder(
                  controller: _pagina,
                  itemCount: _slides.length,
                  onPageChanged: (i) => setState(() => _i = i),
                  itemBuilder: (_, i) {
                    final (l1, l2, texto) = _slides[i];
                    return Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 28),
                      child: Column(
                        children: [
                          Expanded(
                            child: Center(child: Entrada(child: _visual(i))),
                          ),
                          Entrada(
                            ordem: 1,
                            child: Text(l1, textAlign: TextAlign.center, style: serif(34)),
                          ),
                          Entrada(
                            ordem: 2,
                            child: Text(
                              l2,
                              textAlign: TextAlign.center,
                              style: serif(34, cor: Cor.floresta, italico: true),
                            ),
                          ),
                          const SizedBox(height: 14),
                          Entrada(
                            ordem: 3,
                            child: Text(
                              texto,
                              textAlign: TextAlign.center,
                              style: sans(15, cor: Cor.suave, altura: 1.5),
                            ),
                          ),
                        ],
                      ),
                    );
                  },
                ),
              ),
              const SizedBox(height: 18),
              Row(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  for (var i = 0; i < _slides.length; i++)
                    AnimatedContainer(
                      duration: const Duration(milliseconds: 350),
                      curve: Curves.easeOutCubic,
                      margin: const EdgeInsets.symmetric(horizontal: 4),
                      width: i == _i ? 26 : 8,
                      height: 8,
                      decoration: BoxDecoration(
                        color: i == _i ? Cor.floresta : Cor.pedra,
                        borderRadius: BorderRadius.circular(99),
                      ),
                    ),
                ],
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(24, 22, 24, 8),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    FilledButton(onPressed: () => _acesso(true), child: const Text('Criar minha conta')),
                    const SizedBox(height: 10),
                    OutlinedButton.icon(
                      onPressed: estado.verDemo,
                      icon: const Icon(Icons.play_circle_outline),
                      label: const Text('Ver demonstração'),
                    ),
                    const SizedBox(height: 12),
                    Text(
                      'Hack IA Brasil · dados fictícios · não substitui orientação médica',
                      textAlign: TextAlign.center,
                      style: sans(11.5, cor: Cor.suave),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ],
    ),
  );
}

class _Manchas extends StatelessWidget {
  const _Manchas();

  @override
  Widget build(BuildContext context) => Stack(
    children: [
      Positioned(
        top: -60,
        left: -80,
        child: Flutua(altura: 14, segundos: 7, child: _bolha(240, Cor.menta.withValues(alpha: .35))),
      ),
      Positioned(top: 220, right: -90, child: Flutua(altura: 18, segundos: 9, child: _bolha(220, Cor.mentaClara))),
    ],
  );

  Widget _bolha(double t, Color c) => Container(
    width: t,
    height: t,
    decoration: BoxDecoration(
      shape: BoxShape.circle,
      gradient: RadialGradient(colors: [c, c.withValues(alpha: 0)]),
    ),
  );
}

class _VisualVoz extends StatefulWidget {
  const _VisualVoz();

  @override
  State<_VisualVoz> createState() => _VisualVozState();
}

class _VisualVozState extends State<_VisualVoz> with SingleTickerProviderStateMixin {
  late final _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 1600))..repeat();

  @override
  void dispose() {
    _c.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => Column(
    mainAxisSize: MainAxisSize.min,
    children: [
      SizedBox(
        width: 190,
        height: 190,
        child: AnimatedBuilder(
          animation: _c,
          builder: (_, _) => Stack(
            alignment: Alignment.center,
            children: [
              for (final atraso in [0.0, .5])
                Builder(
                  builder: (_) {
                    final v = (_c.value + atraso) % 1;
                    return Container(
                      width: 90 + 100 * v,
                      height: 90 + 100 * v,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: Cor.menta.withValues(alpha: .55 * (1 - v)),
                      ),
                    );
                  },
                ),
              Container(
                width: 92,
                height: 92,
                decoration: const BoxDecoration(color: Cor.floresta, shape: BoxShape.circle),
                child: const Icon(Icons.mic_rounded, color: Cor.marfim, size: 42),
              ),
            ],
          ),
        ),
      ),
      const SizedBox(height: 12),
      Cartao(
        padding: 14,
        child: Text(
          '"Meu pai tem exame quinta às oito, em jejum…"',
          style: sans(13.5, cor: Cor.suave).copyWith(fontStyle: FontStyle.italic),
        ),
      ),
      const SizedBox(height: 8),
      const Etiqueta('Quinta 08:00 · Exame de sangue (José)'),
    ],
  );
}

class _VisualWhats extends StatelessWidget {
  const _VisualWhats();

  Widget _balao(String t, {bool meu = false, int ordem = 0}) => Entrada(
    ordem: ordem,
    child: Align(
      alignment: meu ? Alignment.centerRight : Alignment.centerLeft,
      child: Container(
        margin: const EdgeInsets.symmetric(vertical: 5),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        constraints: const BoxConstraints(maxWidth: 250),
        decoration: BoxDecoration(
          color: meu ? Cor.mentaClara : Colors.white,
          borderRadius: BorderRadius.circular(18),
          boxShadow: [
            BoxShadow(color: Cor.floresta.withValues(alpha: .07), blurRadius: 12, offset: const Offset(0, 4)),
          ],
        ),
        child: Text(t, style: sans(13.5, altura: 1.4)),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) => SizedBox(
    width: 300,
    child: Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        _balao('Oi, João! Aqui é o guia que a Marina preparou para sábado.', meu: true, ordem: 1),
        _balao('Pode dar dipirona pro seu José?', ordem: 3),
        _balao('Não. O José é alérgico a dipirona. Ligue para a Marina.', meu: true, ordem: 5),
      ],
    ),
  );
}
