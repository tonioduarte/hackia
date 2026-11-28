import 'dart:convert';

import 'package:material_ui/material_ui.dart';
import 'package:share_plus/share_plus.dart';

import '../api.dart';
import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';
import 'rotina.dart';

class PerfilTela extends StatelessWidget {
  const PerfilTela({super.key});

  Future<void> _agenda(BuildContext context) async {
    try {
      final ics = await Api.ics();
      await SharePlus.instance.share(
        ShareParams(
          files: [XFile.fromData(utf8.encode(ics), mimeType: 'text/calendar', name: 'cuidai.ics')],
          fileNameOverrides: ['cuidai.ics'],
          subject: 'Rotina cuidAI para o Google Agenda',
        ),
      );
    } catch (_) {
      if (context.mounted) aviso(context, Api.offline);
    }
  }

  Future<void> _editar(BuildContext context) async {
    final c = estado.cuidadora;
    final trab = Map<String, dynamic>.from(
      c['trabalho'] as Map? ?? {'dias': <String>[], 'inicio': '08:00', 'fim': '17:00'},
    );
    final nome = TextEditingController(text: c['nome'] as String?);
    final tel = TextEditingController(text: c['telefone'] as String?);
    final cidade = TextEditingController(text: c['cidade'] as String?);
    final dias = textos(trab['dias']).toSet();
    String ini = trab['inicio'] as String, fim = trab['fim'] as String;
    await folha(context, 'Seu perfil', [
      campo(nome, 'Seu nome'),
      campo(tel, 'Seu WhatsApp com DDD', teclado: TextInputType.phone),
      campo(cidade, 'Cidade'),
      Text('Seu horário de trabalho (para achar choques na rotina)', style: sans(13, cor: Cor.suave)),
      StatefulBuilder(
        builder: (_, set) => Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Wrap(
              spacing: 6,
              children: [
                for (final d in diasNome.keys)
                  FilterChip(
                    label: Text(diasNome[d]!.substring(0, 3)),
                    selected: dias.contains(d),
                    showCheckmark: false,
                    onSelected: (v) => set(() => v ? dias.add(d) : dias.remove(d)),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(child: seletorHora('Entrada', ini, (v) => set(() => ini = v))),
                const SizedBox(width: 10),
                Expanded(child: seletorHora('Saída', fim, (v) => set(() => fim = v))),
              ],
            ),
          ],
        ),
      ),
      Builder(
        builder: (b) => FilledButton(
          onPressed: () {
            if (nome.text.trim().isEmpty) return aviso(b, 'Informe seu nome.');
            var numero = tel.text.replaceAll(RegExp(r'\D'), '');
            if (numero.isNotEmpty && !numero.startsWith('55')) numero = '55$numero';
            c.addAll({
              'nome': nome.text.trim(),
              'telefone': numero,
              'cidade': cidade.text.trim(),
              'trabalho': {
                'dias': [
                  for (final d in diasNome.keys)
                    if (dias.contains(d)) d,
                ],
                'inicio': ini,
                'fim': fim,
              },
            });
            estado.salvar();
            Navigator.of(b).pop();
          },
          child: const Text('Salvar'),
        ),
      ),
    ]);
  }

  Future<void> _servidor(BuildContext context) async {
    final c = TextEditingController(text: estado.apiUrl);
    await folha(context, 'Servidor do cuidAI', [
      Text(
        'Endereço da API em Python (api/main.py). No celular, use o IP do computador na mesma rede.',
        style: sans(13.5, cor: Cor.suave, altura: 1.4),
      ),
      campo(c, 'Endereço', dica: 'http://192.168.0.10:8000/api'),
      Builder(
        builder: (b) => FilledButton(
          onPressed: () {
            estado.definirApi(c.text);
            Navigator.of(b).pop();
          },
          child: const Text('Salvar'),
        ),
      ),
    ]);
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) {
      final c = estado.cuidadora;
      final notif = (estado.dados['notificacoes'] as Map).cast<String, dynamic>();
      Widget alternar(String k, String t, String s) => SwitchListTile(
        value: notif[k] == true,
        activeThumbColor: Cor.floresta,
        title: Text(t, style: sans(14.5, peso: FontWeight.w500)),
        subtitle: Text(s, style: sans(12.5, cor: Cor.suave)),
        onChanged: (v) {
          notif[k] = v;
          estado.salvar();
        },
      );
      return Scaffold(
        appBar: AppBar(title: const Text('Perfil')),
        body: ListView(
          padding: const EdgeInsets.fromLTRB(20, 4, 20, 32),
          children: [
            Entrada(
              child: Cartao(
                onTap: () => _editar(context),
                child: Row(
                  children: [
                    CircleAvatar(
                      radius: 30,
                      backgroundColor: Cor.floresta,
                      child: Text(
                        primeiro(c['nome'] as String? ?? '?').characters.first,
                        style: serif(28, cor: Cor.marfim),
                      ),
                    ),
                    const SizedBox(width: 14),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(c['nome'] as String? ?? '', style: serif(24)),
                          Text(
                            estado.demo ? 'Modo demonstração' : (estado.usuario?['email'] as String? ?? ''),
                            style: sans(13, cor: Cor.suave),
                          ),
                        ],
                      ),
                    ),
                    const Icon(Icons.edit_outlined, color: Cor.suave),
                  ],
                ),
              ),
            ),
            const Rotulo('Google Agenda'),
            Entrada(
              ordem: 1,
              child: Cartao(
                padding: 6,
                child: Column(
                  children: [
                    alternar('remedios', 'Lembrar remédios', '10 minutos antes de cada dose'),
                    alternar('compromissos', 'Lembrar compromissos', '1 hora antes'),
                    ListTile(
                      leading: const Icon(Icons.event_available, color: Cor.floresta),
                      title: Text('Exportar rotina (.ics)', style: sans(14.5, peso: FontWeight.w600)),
                      subtitle: Text('Importe no Google Agenda com os lembretes', style: sans(12.5, cor: Cor.suave)),
                      onTap: () => _agenda(context),
                    ),
                  ],
                ),
              ),
            ),
            const Rotulo('App'),
            Entrada(
              ordem: 2,
              child: Cartao(
                padding: 6,
                child: Column(
                  children: [
                    ListTile(
                      leading: const Icon(Icons.dns_outlined, color: Cor.floresta),
                      title: Text('Servidor do cuidAI', style: sans(14.5, peso: FontWeight.w500)),
                      subtitle: Text(estado.apiUrl, style: sans(12, cor: Cor.suave)),
                      onTap: () => _servidor(context),
                    ),
                    ListTile(
                      leading: const Icon(Icons.restart_alt, color: Cor.floresta),
                      title: Text('Voltar aos dados de exemplo', style: sans(14.5, peso: FontWeight.w500)),
                      onTap: () {
                        estado.resetar();
                        aviso(context, 'Dados de exemplo restaurados.');
                      },
                    ),
                    ListTile(
                      leading: const Icon(Icons.logout, color: Cor.alerta),
                      title: Text(
                        'Sair',
                        style: sans(14.5, peso: FontWeight.w500, cor: Cor.alerta),
                      ),
                      onTap: () {
                        Navigator.of(context).popUntil((r) => r.isFirst);
                        estado.sair();
                      },
                    ),
                  ],
                ),
              ),
            ),
            const Apoio(),
          ],
        ),
      );
    },
  );
}
