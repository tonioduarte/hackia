import 'package:google_fonts/google_fonts.dart';
import 'package:material_ui/material_ui.dart';

class Cor {
  static const floresta = Color(0xFF0F5132);
  static const florestaEscura = Color(0xFF0B3D26);
  static const menta = Color(0xFFB7D9C1);
  static const mentaClara = Color(0xFFE6F1E9);
  static const marfim = Color(0xFFFAF9F4);
  static const pedra = Color(0xFFD6D3C8);
  static const tinta = Color(0xFF1F2A24);
  static const suave = Color(0xFF6B7069);
  static const linha = Color(0xFFE4E1D6);
  static const alerta = Color(0xFF9E3B3B);
  static const alertaFundo = Color(0xFFF5E4E2);
}

TextStyle serif(double tamanho, {Color cor = Cor.tinta, FontWeight peso = FontWeight.w600, bool italico = false}) =>
    GoogleFonts.cormorant(
      fontSize: tamanho,
      color: cor,
      fontWeight: peso,
      fontStyle: italico ? FontStyle.italic : FontStyle.normal,
      height: 1.1,
    );

TextStyle sans(double tamanho, {Color cor = Cor.tinta, FontWeight peso = FontWeight.w400, double? altura}) =>
    GoogleFonts.inter(fontSize: tamanho, color: cor, fontWeight: peso, height: altura);

/// Transição única do app: a tela nova surge com fade e sobe levemente.
class TransicaoSuave extends PageTransitionsBuilder {
  const TransicaoSuave();

  @override
  Duration get transitionDuration => const Duration(milliseconds: 420);

  @override
  Widget buildTransitions<T>(
    PageRoute<T> route,
    BuildContext context,
    Animation<double> animation,
    Animation<double> secondaryAnimation,
    Widget child,
  ) {
    final entrada = CurvedAnimation(parent: animation, curve: Curves.easeOutCubic, reverseCurve: Curves.easeInCubic);
    final saida = CurvedAnimation(parent: secondaryAnimation, curve: Curves.easeOutCubic);
    return FadeTransition(
      opacity: entrada,
      child: SlideTransition(
        position: Tween(begin: const Offset(0, .05), end: Offset.zero).animate(entrada),
        child: FadeTransition(opacity: Tween(begin: 1.0, end: .5).animate(saida), child: child),
      ),
    );
  }
}

ThemeData tema() {
  final base = ThemeData(
    useMaterial3: true,
    colorScheme: ColorScheme.fromSeed(
      seedColor: Cor.floresta,
      primary: Cor.floresta,
      secondary: Cor.menta,
      surface: Cor.marfim,
      onSurface: Cor.tinta,
    ),
  );
  final botao = GoogleFonts.inter(fontWeight: FontWeight.w600, fontSize: 15);
  return base.copyWith(
    scaffoldBackgroundColor: Cor.marfim,
    textTheme: GoogleFonts.interTextTheme(base.textTheme).apply(bodyColor: Cor.tinta, displayColor: Cor.tinta),
    pageTransitionsTheme: PageTransitionsTheme(
      builders: {for (final p in TargetPlatform.values) p: const TransicaoSuave()},
    ),
    appBarTheme: AppBarTheme(
      backgroundColor: Cor.marfim,
      surfaceTintColor: Colors.transparent,
      foregroundColor: Cor.tinta,
      elevation: 0,
      centerTitle: false,
      titleTextStyle: serif(26),
    ),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        backgroundColor: Cor.floresta,
        foregroundColor: Cor.marfim,
        minimumSize: const Size(48, 52),
        shape: const StadiumBorder(),
        textStyle: botao,
      ),
    ),
    outlinedButtonTheme: OutlinedButtonThemeData(
      style: OutlinedButton.styleFrom(
        foregroundColor: Cor.floresta,
        minimumSize: const Size(48, 52),
        shape: const StadiumBorder(),
        side: const BorderSide(color: Cor.pedra),
        textStyle: botao,
      ),
    ),
    textButtonTheme: TextButtonThemeData(
      style: TextButton.styleFrom(foregroundColor: Cor.floresta, textStyle: botao, minimumSize: const Size(44, 44)),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      contentPadding: const EdgeInsets.symmetric(horizontal: 18, vertical: 16),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: const BorderSide(color: Cor.linha),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: const BorderSide(color: Cor.linha),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(16),
        borderSide: const BorderSide(color: Cor.floresta, width: 1.5),
      ),
    ),
    chipTheme: ChipThemeData(
      backgroundColor: Cor.mentaClara,
      selectedColor: Cor.menta,
      side: BorderSide.none,
      shape: const StadiumBorder(),
      labelStyle: sans(13),
    ),
    navigationBarTheme: NavigationBarThemeData(
      backgroundColor: Colors.white,
      surfaceTintColor: Colors.transparent,
      indicatorColor: Cor.menta,
      height: 70,
      labelTextStyle: WidgetStatePropertyAll(sans(12, peso: FontWeight.w500)),
    ),
    snackBarTheme: SnackBarThemeData(
      behavior: SnackBarBehavior.floating,
      backgroundColor: Cor.tinta,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
    ),
    bottomSheetTheme: const BottomSheetThemeData(
      backgroundColor: Cor.marfim,
      surfaceTintColor: Colors.transparent,
      showDragHandle: true,
    ),
    dividerTheme: const DividerThemeData(color: Cor.linha, space: 1),
  );
}
