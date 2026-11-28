import 'package:material_ui/material_ui.dart';

import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';

class RemediosTela extends StatelessWidget {
  const RemediosTela({super.key});

  List<String> get _feitos => (estado.dados['dados_hoje'] as List).cast<String>();

  void _marcar(String chave) {
    final feitos = _feitos..removeWhere((k) => !k.startsWith(dataHoje()));
    feitos.contains(chave) ? feitos.remove(chave) : feitos.add(chave);
    estado.salvar();
  }

  Future<void> _novo(BuildContext context, [Map<String, dynamic>? dono, Map<String, dynamic>? atual]) async {
    if (estado.pessoas.isEmpty) return aviso(context, 'Cadastre alguém na aba Pessoas primeiro.');
    final nome = TextEditingController(text: atual?['nome'] as String?);
    final dose = TextEditingController(text: atual?['dose'] as String?);
    final hs = TextEditingController(text: atual == null ? null : textos(atual['horarios']).join(', '));
    final como = TextEditingController(text: atual?['como'] as String?);
    final estoque = TextEditingController(text: atual?['estoque_dias']?.toString());
    String pessoa = dono?['id'] as String? ?? estado.pessoas.first['id'] as String;
    await folha(context, atual == null ? 'Novo remédio' : 'Editar remédio', [
      DropdownButtonFormField(
        initialValue: pessoa,
        decoration: const InputDecoration(labelText: 'Para quem'),
        items: [
          for (final p in estado.pessoas) DropdownMenuItem(value: p['id'] as String, child: Text(p['nome'] as String)),
        ],
        onChanged: (v) => pessoa = v!,
      ),
      campo(nome, 'Remédio', dica: 'Nome e dosagem, como na receita'),
      campo(dose, 'Dose', dica: '1 comprimido'),
      campo(hs, 'Horários', dica: '08:00, 20:00 (vazio = só quando precisar)'),
      campo(como, 'Como dar', dica: 'Conforme receita'),
      campo(estoque, 'Dá para quantos dias?', teclado: TextInputType.number),
      Builder(
        builder: (c) => FilledButton(
          onPressed: () {
            final horas = separar(hs.text);
            if (nome.text.trim().isEmpty) return aviso(c, 'Informe o remédio.');
            if (horas.any((h) => !RegExp(r'^\d\d:\d\d$').hasMatch(h))) return aviso(c, 'Use horários como 08:00.');
            if (atual != null) (dono!['remedios'] as List).remove(atual);
            (estado.pessoa(pessoa)!['remedios'] as List).add({
              'nome': nome.text.trim(),
              'dose': dose.text.trim(),
              'horarios': horas,
              'como': como.text.trim().isEmpty ? 'Conforme receita' : como.text.trim(),
              'estoque_dias': int.tryParse(estoque.text) ?? 30,
            });
            estado.salvar();
            Navigator.of(c).pop();
          },
          child: const Text('Salvar'),
        ),
      ),
      if (atual != null) botaoRemover('Remover ${atual['nome']}?', () => (dono!['remedios'] as List).remove(atual)),
    ]);
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) {
      final doses = <(String, Map<String, dynamic>, Map<String, dynamic>)>[];
      final quandoPrecisar = <(Map<String, dynamic>, Map<String, dynamic>)>[];
      for (final p in estado.pessoas) {
        for (final r in (p['remedios'] as List).cast<Map<String, dynamic>>()) {
          final hs = textos(r['horarios']);
          if (hs.isEmpty) quandoPrecisar.add((p, r));
          for (final h in hs) {
            doses.add((h, p, r));
          }
        }
      }
      doses.sort((a, b) => a.$1.compareTo(b.$1));
      String chave(String h, Map p, Map r) => '${dataHoje()}|${p['id']}|${r['nome']}|$h';
      final feitas = doses.where((d) => _feitos.contains(chave(d.$1, d.$2, d.$3))).length;
      final progresso = doses.isEmpty ? 0.0 : feitas / doses.length;
      return Scaffold(
        floatingActionButton: FloatingActionButton.extended(
          onPressed: () => _novo(context),
          backgroundColor: Cor.floresta,
          foregroundColor: Cor.marfim,
          icon: const Icon(Icons.add),
          label: const Text('Remédio'),
        ),
        body: SafeArea(
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 12, 20, 100),
            children: [
              const Entrada(child: Titulo('Remédios', 'Doses de hoje e estoque. Sempre conforme a receita.')),
              const SizedBox(height: 18),
              Entrada(
                ordem: 1,
                child: Cartao(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Text('$feitas de ${doses.length}', style: serif(30, cor: Cor.floresta)),
                          const SizedBox(width: 8),
                          Text('doses de hoje', style: sans(13.5, cor: Cor.suave)),
                        ],
                      ),
                      const SizedBox(height: 10),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(99),
                        child: TweenAnimationBuilder<double>(
                          tween: Tween(end: progresso),
                          duration: const Duration(milliseconds: 600),
                          curve: Curves.easeOutCubic,
                          builder: (_, v, _) => LinearProgressIndicator(
                            value: v,
                            minHeight: 10,
                            backgroundColor: Cor.mentaClara,
                            color: Cor.floresta,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              ),
              if (doses.isEmpty) const Vazio(Icons.medication_outlined, 'Nenhum remédio com horário cadastrado.'),
              if (doses.isNotEmpty) const Rotulo('Hoje'),
              for (final (k, (h, p, r)) in doses.indexed)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Entrada(
                    ordem: k + 2,
                    child: Builder(
                      builder: (_) {
                        final feito = _feitos.contains(chave(h, p, r));
                        return Cartao(
                          padding: 12,
                          cor: feito ? Cor.mentaClara : Colors.white,
                          borda: feito ? Cor.menta : null,
                          onTap: () => _marcar(chave(h, p, r)),
                          child: Row(
                            children: [
                              AnimatedContainer(
                                duration: const Duration(milliseconds: 250),
                                width: 28,
                                height: 28,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  color: feito ? Cor.floresta : Colors.transparent,
                                  border: Border.all(color: feito ? Cor.floresta : Cor.pedra, width: 2),
                                ),
                                child: feito ? const Icon(Icons.check, size: 16, color: Cor.marfim) : null,
                              ),
                              const SizedBox(width: 12),
                              SizedBox(
                                width: 50,
                                child: Text(h, style: serif(18, cor: Cor.floresta)),
                              ),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    AnimatedDefaultTextStyle(
                                      duration: const Duration(milliseconds: 250),
                                      style: sans(
                                        14.5,
                                        peso: FontWeight.w600,
                                        cor: feito ? Cor.suave : Cor.tinta,
                                      ).copyWith(decoration: feito ? TextDecoration.lineThrough : null),
                                      child: Text(r['nome'] as String),
                                    ),
                                    Text(
                                      '${p['nome']} · ${r['dose']} · ${r['como']}',
                                      style: sans(12.5, cor: Cor.suave),
                                    ),
                                  ],
                                ),
                              ),
                            ],
                          ),
                        );
                      },
                    ),
                  ),
                ),
              if (quandoPrecisar.isNotEmpty) const Rotulo('Só quando precisar'),
              for (final (p, r) in quandoPrecisar)
                Padding(
                  padding: const EdgeInsets.only(bottom: 8),
                  child: Cartao(
                    padding: 14,
                    child: Text(
                      '${r['nome']} (${p['nome']}) · ${r['dose']}. ${r['como']}',
                      style: sans(13.5, altura: 1.4),
                    ),
                  ),
                ),
              if (estado.pessoas.isNotEmpty) const Rotulo('Estoque · toque para editar'),
              for (final p in estado.pessoas)
                for (final r in (p['remedios'] as List).cast<Map<String, dynamic>>())
                  Padding(
                    padding: const EdgeInsets.only(bottom: 8),
                    child: Cartao(
                      padding: 12,
                      onTap: () => _novo(context, p, r),
                      child: Row(
                        children: [
                          Expanded(child: Text('${r['nome']} · ${p['nome']}', style: sans(13.5))),
                          Etiqueta('${r['estoque_dias']} dias', alerta: (r['estoque_dias'] as num? ?? 99) <= 5),
                          const SizedBox(width: 6),
                          const Icon(Icons.edit_outlined, size: 17, color: Cor.suave),
                        ],
                      ),
                    ),
                  ),
            ],
          ),
        ),
      );
    },
  );
}
