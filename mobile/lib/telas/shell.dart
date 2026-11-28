import 'package:material_ui/material_ui.dart';

import '../estado.dart';
import 'inicio.dart';
import 'pessoas.dart';
import 'remedios.dart';
import 'rotina.dart';
import 'substituicao.dart';

class Shell extends StatelessWidget {
  const Shell({super.key});

  static const _telas = [Inicio(), PessoasTela(), RotinaTela(), RemediosTela(), SubstituicaoTela()];

  @override
  Widget build(BuildContext context) => ValueListenableBuilder<int>(
    valueListenable: abaAtual,
    builder: (_, aba, _) => Scaffold(
      body: AnimatedSwitcher(
        duration: const Duration(milliseconds: 380),
        switchInCurve: Curves.easeOutCubic,
        switchOutCurve: Curves.easeInCubic,
        transitionBuilder: (c, a) => FadeTransition(
          opacity: a,
          child: SlideTransition(
            position: Tween(begin: const Offset(0, .025), end: Offset.zero).animate(a),
            child: c,
          ),
        ),
        child: KeyedSubtree(key: ValueKey(aba), child: _telas[aba]),
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: aba,
        onDestinationSelected: (i) => abaAtual.value = i,
        animationDuration: const Duration(milliseconds: 450),
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.home_outlined),
            selectedIcon: Icon(Icons.home_rounded),
            label: 'Início',
          ),
          NavigationDestination(
            icon: Icon(Icons.favorite_border),
            selectedIcon: Icon(Icons.favorite_rounded),
            label: 'Pessoas',
          ),
          NavigationDestination(
            icon: Icon(Icons.calendar_today_outlined),
            selectedIcon: Icon(Icons.calendar_today),
            label: 'Rotina',
          ),
          NavigationDestination(
            icon: Icon(Icons.medication_outlined),
            selectedIcon: Icon(Icons.medication),
            label: 'Remédios',
          ),
          NavigationDestination(
            icon: Icon(Icons.handshake_outlined),
            selectedIcon: Icon(Icons.handshake),
            label: 'Substituição',
          ),
        ],
      ),
    ),
  );
}
