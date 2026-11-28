import 'package:material_ui/material_ui.dart';

import 'estado.dart';
import 'moldura.dart';
import 'tema.dart';
import 'telas/boas_vindas.dart';
import 'telas/shell.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await estado.iniciar();
  runApp(const CuidAI());
}

class CuidAI extends StatelessWidget {
  const CuidAI({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'cuidAI',
        debugShowCheckedModeBanner: false,
        theme: tema(),
        builder: (_, child) => Moldura(child: child!),
        home: ListenableBuilder(
          listenable: estado,
          builder: (_, _) => AnimatedSwitcher(
            duration: const Duration(milliseconds: 550),
            switchInCurve: Curves.easeOutCubic,
            switchOutCurve: Curves.easeInCubic,
            child: estado.usuario == null
                ? const BoasVindas(key: ValueKey('fora'))
                : const Shell(key: ValueKey('dentro')),
          ),
        ),
      );
}
