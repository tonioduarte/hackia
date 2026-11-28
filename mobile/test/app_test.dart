import 'package:cuidai/telas/boas_vindas.dart';
import 'package:cuidai/tema.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:material_ui/material_ui.dart';

void main() {
  GoogleFonts.config.allowRuntimeFetching = false;

  testWidgets('boas-vindas mostra a proposta e os botões de entrada', (t) async {
    await t.pumpWidget(MaterialApp(theme: tema(), home: const BoasVindas()));
    await t.pump(const Duration(seconds: 2));
    expect(find.text('Criar minha conta'), findsOneWidget);
    expect(find.text('Ver demonstração'), findsOneWidget);
  });
}
