import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';

import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';

void abrirFicha(BuildContext context, Map<String, dynamic> p) =>
    Navigator.of(context).push(MaterialPageRoute(builder: (_) => FichaTela(p['id'] as String)));

class PessoasTela extends StatelessWidget {
  const PessoasTela({super.key});

  Future<void> _nova(BuildContext context) async {
    final nome = TextEditingController(), relacao = TextEditingController(), idade = TextEditingController();
    final cond = TextEditingController(), alerg = TextEditingController(), cuid = TextEditingController();
    await folha(context, 'Nova pessoa', [
      campo(nome, 'Nome'),
      Row(children: [
        Expanded(child: campo(relacao, 'Relação', dica: 'Mãe, filho…')),
        const SizedBox(width: 10),
        SizedBox(width: 110, child: campo(idade, 'Idade', teclado: TextInputType.number)),
      ]),
      campo(cond, 'Condições e deficiências', dica: 'Separe por vírgula'),
      campo(alerg, 'Alergias', dica: 'Separe por vírgula'),
      campo(cuid, 'Cuidados importantes', dica: 'Um por linha', linhas: 3),
      Builder(
        builder: (c) => FilledButton(
          onPressed: () {
            if (nome.text.trim().isEmpty) return aviso(c, 'Informe o nome.');
            final cor = coresPessoa[estado.pessoas.length % coresPessoa.length];
            estado.pessoas.add({
              'id': estado.novoId('p', estado.pessoas), 'nome': nome.text.trim(), 'relacao': relacao.text.trim(),
              'idade': int.tryParse(idade.text) ?? 0, 'cor': cor[0], 'texto': cor[1],
              'condicoes': separar(cond.text), 'alergias': separar(alerg.text), 'remedios': <dynamic>[],
              'cuidados': cuid.text.split('\n').map((x) => x.trim()).where((x) => x.isNotEmpty).toList(),
              'contatos': <dynamic>[], 'ficha': <dynamic>[],
            });
            estado.salvar();
            Navigator.of(c).pop();
          },
          child: const Text('Salvar'),
        ),
      ),
    ]);
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: estado,
        builder: (context, _) => Scaffold(
          floatingActionButton: FloatingActionButton.extended(
            onPressed: () => _nova(context),
            backgroundColor: Cor.floresta,
            foregroundColor: Cor.marfim,
            icon: const Icon(Icons.person_add_alt),
            label: const Text('Nova pessoa'),
          ),
          body: SafeArea(
            child: ListView(padding: const EdgeInsets.fromLTRB(20, 12, 20, 100), children: [
              const Entrada(child: Titulo('Pessoas cuidadas', 'Toque para abrir a ficha completa.')),
              const SizedBox(height: 16),
              if (estado.pessoas.isEmpty) const Vazio(Icons.favorite_border, 'Ninguém cadastrado ainda.'),
              for (final (k, p) in estado.pessoas.indexed)
                Padding(
                  padding: const EdgeInsets.only(bottom: 12),
                  child: Entrada(
                    ordem: k + 1,
                    child: Cartao(
                      onTap: () => abrirFicha(context, p),
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Row(children: [
                          AvatarPessoa(p),
                          const SizedBox(width: 12),
                          Expanded(
                            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                              Text(p['nome'] as String, style: serif(25)),
                              Text('${p['relacao']} · ${p['idade']} anos', style: sans(13, cor: Cor.suave)),
                            ]),
                          ),
                          const Icon(Icons.chevron_right, color: Cor.suave),
                        ]),
                        const SizedBox(height: 12),
                        Wrap(spacing: 6, runSpacing: 6, children: [
                          for (final c in textos(p['condicoes'])) Etiqueta(c),
                          for (final a in textos(p['alergias'])) Etiqueta(a, alerta: true),
                        ]),
                      ]),
                    ),
                  ),
                ),
            ]),
          ),
        ),
      );
}

class FichaTela extends StatelessWidget {
  const FichaTela(this.id, {super.key});
  final String id;

  Widget _secao(int ordem, String titulo, IconData icone, Widget corpo) => Padding(
        padding: const EdgeInsets.only(bottom: 12),
        child: Entrada(
          ordem: ordem,
          child: Cartao(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Icon(icone, size: 19, color: Cor.floresta),
                const SizedBox(width: 8),
                Expanded(child: Text(titulo, style: serif(21))),
              ]),
              const SizedBox(height: 10),
              corpo,
            ]),
          ),
        ),
      );

  Widget _itens(List<String> itens) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final i in itens)
            Padding(
              padding: const EdgeInsets.only(bottom: 7),
              child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Container(
                    margin: const EdgeInsets.only(top: 7, right: 10),
                    width: 6,
                    height: 6,
                    decoration: const BoxDecoration(color: Cor.menta, shape: BoxShape.circle)),
                Expanded(child: Text(i, style: sans(14, altura: 1.45))),
              ]),
            ),
        ],
      );

  @override
  Widget build(BuildContext context) => ListenableBuilder(
        listenable: estado,
        builder: (context, _) {
          final p = estado.pessoa(id);
          if (p == null) return const Scaffold();
          final fundo = corHex(p['cor'] as String?);
          final texto = corHex(p['texto'] as String?, Cor.marfim);
          final remedios = (p['remedios'] as List).cast<Map<String, dynamic>>();
          final rotina = estado.rotina.where((r) => r['pessoa'] == id).toList();
          final ficha = (p['ficha'] as List? ?? []).cast<Map<String, dynamic>>();
          final contatos = (p['contatos'] as List).cast<Map<String, dynamic>>();
          var o = 0;
          return Scaffold(
            body: CustomScrollView(slivers: [
              SliverAppBar(
                pinned: true,
                expandedHeight: 210,
                backgroundColor: fundo,
                foregroundColor: texto,
                actions: [
                  IconButton(
                    tooltip: 'Compartilhar ficha',
                    icon: const Icon(Icons.ios_share),
                    onPressed: () => SharePlus.instance.share(
                        ShareParams(text: estado.fichaTexto(p), subject: 'Ficha de cuidado: ${p['nome']}')),
                  ),
                ],
                flexibleSpace: FlexibleSpaceBar(
                  titlePadding: const EdgeInsetsDirectional.only(start: 56, bottom: 14),
                  title: Text(p['nome'] as String, style: serif(26, cor: texto)),
                  background: Stack(children: [
                    Positioned(
                        right: -40,
                        top: -30,
                        child: Container(
                            width: 200,
                            height: 200,
                            decoration: BoxDecoration(shape: BoxShape.circle, color: texto.withValues(alpha: .08)))),
                    Positioned(
                      left: 22,
                      bottom: 56,
                      child: Row(children: [
                        Container(
                          padding: const EdgeInsets.all(3),
                          decoration: BoxDecoration(shape: BoxShape.circle, color: texto.withValues(alpha: .3)),
                          child: AvatarPessoa(p, tamanho: 58),
                        ),
                        const SizedBox(width: 14),
                        Text('${p['relacao']} · ${p['idade']} anos', style: sans(14, cor: texto.withValues(alpha: .85))),
                      ]),
                    ),
                  ]),
                ),
              ),
              SliverPadding(
                padding: const EdgeInsets.fromLTRB(18, 18, 18, 32),
                sliver: SliverList.list(children: [
                  _secao(o++, 'Condições', Icons.health_and_safety_outlined,
                      Wrap(spacing: 6, runSpacing: 6, children: [for (final c in textos(p['condicoes'])) Etiqueta(c)])),
                  _secao(
                      o++,
                      'Alergias',
                      Icons.warning_amber_rounded,
                      textos(p['alergias']).isEmpty
                          ? Text('Nenhuma alergia informada.', style: sans(14, cor: Cor.suave))
                          : Wrap(
                              spacing: 6,
                              runSpacing: 6,
                              children: [for (final a in textos(p['alergias'])) Etiqueta(a, alerta: true)])),
                  if (remedios.isNotEmpty)
                    _secao(
                        o++,
                        'Remédios',
                        Icons.medication_outlined,
                        _itens([
                          for (final r in remedios)
                            '${r['nome']} · ${r['dose']} · ${textos(r['horarios']).isEmpty ? 'só quando precisar' : textos(r['horarios']).join(', ')}. ${r['como']}'
                        ])),
                  if (rotina.isNotEmpty)
                    _secao(
                        o++,
                        'Rotina',
                        Icons.calendar_today_outlined,
                        _itens([
                          for (final r in rotina)
                            '${r['titulo']}: ${textos(r['dias']).map((d) => diasNome[d]!.substring(0, 3)).join(', ')}, ${r['inicio']}–${r['fim']}'
                        ])),
                  _secao(
                      o++,
                      'Cuidados importantes',
                      Icons.favorite_border,
                      textos(p['cuidados']).isEmpty
                          ? Text('Nenhum cuidado cadastrado ainda.', style: sans(14, cor: Cor.suave))
                          : _itens(textos(p['cuidados']))),
                  for (final s in ficha)
                    _secao(o++, s['titulo'] as String, Icons.notes_rounded, _itens(textos(s['itens']))),
                  if (contatos.isNotEmpty)
                    _secao(
                      o++,
                      'Contatos',
                      Icons.call_outlined,
                      Column(children: [
                        for (final c in contatos)
                          ListTile(
                            contentPadding: EdgeInsets.zero,
                            title: Text(c['nome'] as String, style: sans(14, peso: FontWeight.w500)),
                            subtitle: Text(c['telefone'] as String, style: sans(12.5, cor: Cor.suave)),
                            trailing: IconButton.filledTonal(
                              style: IconButton.styleFrom(backgroundColor: Cor.mentaClara),
                              icon: const Icon(Icons.call, color: Cor.floresta, size: 20),
                              onPressed: () => launchUrl(Uri.parse('tel:${c['telefone']}')),
                            ),
                          ),
                      ]),
                    ),
                  OutlinedButton.icon(
                    onPressed: () => SharePlus.instance.share(
                        ShareParams(text: estado.fichaTexto(p), subject: 'Ficha de cuidado: ${p['nome']}')),
                    icon: const Icon(Icons.description_outlined),
                    label: const Text('Compartilhar como documento'),
                  ),
                  const Apoio(),
                ]),
              ),
            ]),
          );
        },
      );
}
