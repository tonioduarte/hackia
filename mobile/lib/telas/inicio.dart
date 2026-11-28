import 'package:material_ui/material_ui.dart';

import '../api.dart';
import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';
import 'perfil.dart';
import 'pessoas.dart';
import 'whatsapp.dart';

class Inicio extends StatefulWidget {
  const Inicio({super.key});

  @override
  State<Inicio> createState() => _InicioState();
}

class _InicioState extends State<Inicio> {
  late Future<Map<String, dynamic>> _carga = Api.carga();

  Future<void> _atualizar() async {
    setState(() => _carga = Api.carga());
    await _carga.catchError((_) => <String, dynamic>{});
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) {
      final nome = primeiro(estado.cuidadora['nome'] as String? ?? '');
      final evs = estado.eventos(dia: hoje());
      final acabando = [
        for (final p in estado.pessoas)
          for (final r in (p['remedios'] as List).cast<Map<String, dynamic>>())
            if ((r['estoque_dias'] as num? ?? 99) <= 5) (p, r),
      ];
      var i = 0;
      return SafeArea(
        child: RefreshIndicator(
          color: Cor.floresta,
          onRefresh: _atualizar,
          child: ListView(
            padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
            children: [
              Entrada(
                ordem: i++,
                child: Row(
                  children: [
                    const Marca(tamanho: 24),
                    const Spacer(),
                    IconButton.filledTonal(
                      tooltip: 'Perfil',
                      style: IconButton.styleFrom(backgroundColor: Cor.mentaClara),
                      onPressed: () =>
                          Navigator.of(context).push(MaterialPageRoute(builder: (_) => const PerfilTela())),
                      icon: const Icon(Icons.person_outline, color: Cor.floresta),
                    ),
                  ],
                ),
              ),
              Entrada(
                ordem: i++,
                child: Titulo('Olá, $nome.', 'Tudo sobre quem você cuida, num lugar só. Só você tem o cadastro.'),
              ),
              const SizedBox(height: 18),
              Entrada(ordem: i++, child: _CartaoCarga(_carga)),
              if (estado.demo) ...[
                const SizedBox(height: 12),
                Entrada(
                  ordem: i++,
                  child: Cartao(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Expanded(child: Text('João está com o José', style: serif(23))),
                            const Etiqueta('Ao vivo'),
                          ],
                        ),
                        Text('Quinta · ele confirma cada tarefa pelo WhatsApp', style: sans(12.5, cor: Cor.suave)),
                        const SizedBox(height: 12),
                        const PainelEscala(compacto: true),
                        const SizedBox(height: 6),
                        Align(
                          alignment: Alignment.centerRight,
                          child: TextButton.icon(
                            onPressed: () =>
                                Navigator.of(context).push(MaterialPageRoute(builder: (_) => const WhatsappTela())),
                            icon: const Icon(Icons.chat_outlined, size: 18),
                            label: const Text('Abrir o WhatsApp do João'),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ],
              const SizedBox(height: 12),
              Entrada(
                ordem: i++,
                child: Row(
                  children: [
                    _numero('${estado.pessoas.length}', 'pessoas'),
                    const SizedBox(width: 10),
                    _numero('${estado.dosesPorDia}', 'doses/dia'),
                    const SizedBox(width: 10),
                    _numero('${estado.substituicoes.length}', 'substituições'),
                  ],
                ),
              ),
              for (final (p, r) in acabando)
                Padding(
                  padding: const EdgeInsets.only(top: 10),
                  child: Cartao(
                    cor: Cor.alertaFundo,
                    borda: Cor.alertaFundo,
                    padding: 14,
                    onTap: () => abaAtual.value = 3,
                    child: Row(
                      children: [
                        const Icon(Icons.inventory_2_outlined, color: Cor.alerta, size: 20),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Text(
                            '${(r['nome'] as String).split(' ').first} de ${p['nome']} acaba em ${r['estoque_dias']} dias',
                            style: sans(13.5, cor: Cor.alerta, peso: FontWeight.w600),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              const Rotulo('Quem você cuida'),
              if (estado.pessoas.isEmpty)
                Cartao(
                  onTap: () => abaAtual.value = 1,
                  child: Text('Cadastre a primeira pessoa na aba Pessoas.', style: sans(14, cor: Cor.suave)),
                )
              else
                SizedBox(
                  height: 168,
                  child: ListView.separated(
                    scrollDirection: Axis.horizontal,
                    clipBehavior: Clip.none,
                    itemCount: estado.pessoas.length,
                    separatorBuilder: (_, _) => const SizedBox(width: 12),
                    itemBuilder: (_, k) {
                      final p = estado.pessoas[k];
                      return Entrada(
                        ordem: i + k,
                        child: SizedBox(
                          width: 168,
                          child: Cartao(
                            onTap: () => abrirFicha(context, p),
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                AvatarPessoa(p, tamanho: 40),
                                const SizedBox(height: 10),
                                Text(p['nome'] as String, style: serif(23)),
                                Text('${p['relacao']} · ${p['idade']} anos', style: sans(12.5, cor: Cor.suave)),
                                const Spacer(),
                                if (textos(p['alergias']).isNotEmpty)
                                  Etiqueta(textos(p['alergias']).first, alerta: true)
                                else
                                  Text(
                                    'Ver ficha →',
                                    style: sans(12.5, cor: Cor.floresta, peso: FontWeight.w600),
                                  ),
                              ],
                            ),
                          ),
                        ),
                      );
                    },
                  ),
                ),
              Rotulo('Hoje · ${diasNome[hoje()]}'),
              if (evs.isEmpty)
                const Vazio(Icons.wb_sunny_outlined, 'Nada marcado para hoje.')
              else
                Cartao(
                  padding: 6,
                  child: Column(
                    children: [
                      for (final (k, e) in evs.take(6).indexed) ...[
                        if (k > 0) const Divider(indent: 16, endIndent: 16),
                        ListTile(
                          leading: SizedBox(
                            width: 52,
                            child: Text(e['inicio'] as String, style: serif(19, cor: Cor.floresta)),
                          ),
                          title: Text(e['titulo'] as String, style: sans(14.5, peso: FontWeight.w600)),
                          subtitle: Text(nomePessoa(e['pessoa'] as String), style: sans(12.5, cor: Cor.suave)),
                          trailing: Icon(
                            e['tipo'] == 'remedio' ? Icons.medication_outlined : Icons.event_outlined,
                            color: Cor.suave,
                            size: 20,
                          ),
                        ),
                      ],
                      TextButton(onPressed: () => abaAtual.value = 2, child: Text('Ver a rotina (${evs.length})')),
                    ],
                  ),
                ),
              const Apoio(),
            ],
          ),
        ),
      );
    },
  );

  Widget _numero(String n, String rotulo) => Expanded(
    child: Cartao(
      padding: 14,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(n, style: serif(30, cor: Cor.floresta)),
          Text(rotulo, style: sans(12, cor: Cor.suave)),
        ],
      ),
    ),
  );
}

class _CartaoCarga extends StatelessWidget {
  const _CartaoCarga(this.carga);
  final Future<Map<String, dynamic>> carga;

  @override
  Widget build(BuildContext context) => Container(
    padding: const EdgeInsets.all(22),
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(26),
      gradient: const LinearGradient(
        colors: [Cor.floresta, Cor.florestaEscura],
        begin: Alignment.topLeft,
        end: Alignment.bottomRight,
      ),
    ),
    child: FutureBuilder(
      future: carga,
      builder: (_, s) {
        final c = s.data;
        final horas = c == null ? '—' : '${(c['horas_semana'] as num).round()} h';
        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'O PESO DA SUA SEMANA',
              style: sans(11, cor: Cor.menta, peso: FontWeight.w600).copyWith(letterSpacing: 1.6),
            ),
            const SizedBox(height: 8),
            AnimatedSwitcher(
              duration: const Duration(milliseconds: 400),
              child: Text(
                horas,
                key: ValueKey(horas),
                style: serif(52, cor: Cor.marfim),
              ),
            ),
            Text(
              s.hasError
                  ? 'Sem conexão com o servidor do cuidAI.'
                  : c == null
                  ? 'Calculando…'
                  : 'de cuidado · ${c['tarefas_so_dela']} tarefas só suas · ${c['choques']} choques de horário',
              style: sans(13.5, cor: Cor.marfim.withValues(alpha: .85), altura: 1.4),
            ),
            const SizedBox(height: 14),
            Row(
              mainAxisAlignment: MainAxisAlignment.end,
              children: [
                FilledButton.icon(
                  onPressed: () => abaAtual.value = 4,
                  style: FilledButton.styleFrom(
                    backgroundColor: Cor.menta,
                    foregroundColor: Cor.florestaEscura,
                    minimumSize: const Size(0, 42),
                  ),
                  icon: const Icon(Icons.handshake_outlined, size: 18),
                  label: const Text('Pedir ajuda'),
                ),
              ],
            ),
          ],
        );
      },
    ),
  );
}
