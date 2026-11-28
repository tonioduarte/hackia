import 'package:flutter/foundation.dart' show kIsWeb;
import 'package:material_ui/material_ui.dart';
import 'package:cross_file/cross_file.dart';
import 'package:record/record.dart';
import 'package:speech_to_text/speech_to_text.dart';

import '../api.dart';
import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';

List<String> horarios() => [for (var m = 5 * 60; m <= 23 * 60; m += 15) hhmm(m)];

class RotinaTela extends StatefulWidget {
  const RotinaTela({super.key});

  @override
  State<RotinaTela> createState() => _RotinaTelaState();
}

class _RotinaTelaState extends State<RotinaTela> {
  String _dia = hoje();
  String? _quem;

  Future<void> _novo([Map<String, dynamic>? item]) async {
    if (estado.pessoas.isEmpty) return aviso(context, 'Cadastre alguém na aba Pessoas primeiro.');
    final titulo = TextEditingController(text: item?['titulo'] as String?);
    final detalhes = TextEditingController(text: item?['detalhes'] as String?);
    String pessoa = item?['pessoa'] as String? ?? _quem ?? estado.pessoas.first['id'] as String;
    String ini = item?['inicio'] as String? ?? '08:00', fim = item?['fim'] as String? ?? '09:00';
    final escolhidos = item == null ? {_dia} : textos(item['dias']).toSet();
    await folha(context, item == null ? 'Novo compromisso' : 'Editar compromisso', [
      campo(titulo, 'O quê', dica: 'Consulta, terapia, escola…'),
      StatefulBuilder(
        builder: (c, set) => Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            DropdownButtonFormField(
              initialValue: pessoa,
              decoration: const InputDecoration(labelText: 'Quem'),
              items: [
                for (final p in estado.pessoas)
                  DropdownMenuItem(value: p['id'] as String, child: Text(p['nome'] as String)),
              ],
              onChanged: (v) => pessoa = v!,
            ),
            const SizedBox(height: 12),
            Wrap(
              spacing: 6,
              children: [
                for (final d in dias)
                  FilterChip(
                    label: Text(diasNome[d]!.substring(0, 3)),
                    selected: escolhidos.contains(d),
                    showCheckmark: false,
                    onSelected: (v) => set(() => v ? escolhidos.add(d) : escolhidos.remove(d)),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                Expanded(child: _hora('Início', ini, (v) => set(() => ini = v))),
                const SizedBox(width: 10),
                Expanded(child: _hora('Fim', fim, (v) => set(() => fim = v))),
              ],
            ),
          ],
        ),
      ),
      campo(detalhes, 'Detalhes para quem for substituir', linhas: 2),
      Builder(
        builder: (c) => FilledButton(
          onPressed: () {
            if (titulo.text.trim().isEmpty || escolhidos.isEmpty) return aviso(c, 'Preencha o quê e os dias.');
            if (minutos(fim) <= minutos(ini)) return aviso(c, 'O fim precisa ser depois do início.');
            final novo = {
              'id': item?['id'] ?? estado.novoId('r', estado.rotina),
              'pessoa': pessoa,
              'titulo': titulo.text.trim(),
              'dias': [
                for (final d in dias)
                  if (escolhidos.contains(d)) d,
              ],
              'inicio': ini,
              'fim': fim,
              'detalhes': detalhes.text.trim(),
            };
            item == null ? estado.rotina.add(novo) : item.addAll(novo);
            estado.salvar();
            Navigator.of(c).pop();
          },
          child: Text(item == null ? 'Adicionar' : 'Salvar'),
        ),
      ),
      if (item != null) botaoRemover('Remover "${item['titulo']}"?', () => estado.rotina.remove(item)),
    ]);
  }

  void _remover(Map<String, dynamic> e) async {
    final ok = await showDialog<bool>(
      context: context,
      builder: (c) => AlertDialog(
        backgroundColor: Cor.marfim,
        title: Text('Remover "${e['titulo']}"?', style: serif(24)),
        content: const Text('Sai de todos os dias da rotina.'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(c, false), child: const Text('Cancelar')),
          FilledButton(onPressed: () => Navigator.pop(c, true), child: const Text('Remover')),
        ],
      ),
    );
    if (ok == true) {
      estado.rotina.removeWhere((r) => r['id'] == e['id']);
      estado.salvar();
    }
  }

  @override
  Widget build(BuildContext context) => ListenableBuilder(
    listenable: estado,
    builder: (context, _) {
      if (estado.pessoa(_quem) == null) _quem = null;
      final evs = [
        for (final e in estado.eventos(dia: _dia))
          if (_quem == null || e['pessoa'] == _quem) e,
      ];
      return Scaffold(
        floatingActionButton: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.end,
          children: [
            FloatingActionButton.small(
              heroTag: 'novo',
              tooltip: 'Novo compromisso',
              onPressed: _novo,
              backgroundColor: Cor.mentaClara,
              foregroundColor: Cor.floresta,
              child: const Icon(Icons.add),
            ),
            const SizedBox(height: 10),
            FloatingActionButton.extended(
              heroTag: 'voz',
              onPressed: () => Navigator.of(context).push(MaterialPageRoute(builder: (_) => const RelatoTela())),
              backgroundColor: Cor.floresta,
              foregroundColor: Cor.marfim,
              icon: const Icon(Icons.mic_rounded),
              label: const Text('Contar a rotina'),
            ),
          ],
        ),
        body: SafeArea(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Padding(
                padding: EdgeInsets.fromLTRB(20, 12, 20, 12),
                child: Entrada(child: Titulo('Rotina', 'Horários de cada pessoa e os remédios do dia.')),
              ),
              SizedBox(
                height: 64,
                child: ListView(
                  scrollDirection: Axis.horizontal,
                  padding: const EdgeInsets.symmetric(horizontal: 16),
                  children: [
                    for (final d in dias)
                      GestureDetector(
                        onTap: () => setState(() => _dia = d),
                        child: AnimatedContainer(
                          duration: const Duration(milliseconds: 300),
                          curve: Curves.easeOutCubic,
                          width: 56,
                          margin: const EdgeInsets.symmetric(horizontal: 4),
                          decoration: BoxDecoration(
                            color: d == _dia ? Cor.floresta : Colors.white,
                            borderRadius: BorderRadius.circular(18),
                            border: Border.all(color: d == _dia ? Cor.floresta : Cor.linha),
                          ),
                          child: Column(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Text(
                                diasNome[d]!.substring(0, 3),
                                style: sans(13, cor: d == _dia ? Cor.marfim : Cor.tinta, peso: FontWeight.w600),
                              ),
                              if (d == hoje())
                                Container(
                                  margin: const EdgeInsets.only(top: 4),
                                  width: 5,
                                  height: 5,
                                  decoration: BoxDecoration(
                                    shape: BoxShape.circle,
                                    color: d == _dia ? Cor.menta : Cor.floresta,
                                  ),
                                ),
                            ],
                          ),
                        ),
                      ),
                  ],
                ),
              ),
              SizedBox(
                height: 52,
                child: ListView(
                  scrollDirection: Axis.horizontal,
                  padding: const EdgeInsets.fromLTRB(16, 10, 16, 0),
                  children: [
                    _filtro(null, 'Todos', Cor.floresta),
                    for (final p in estado.pessoas)
                      _filtro(
                        p['id'] as String,
                        p['nome'] as String,
                        corHex(p['cor'] as String?),
                        corHex(p['texto'] as String?, Cor.marfim),
                      ),
                  ],
                ),
              ),
              Expanded(
                child: AnimatedSwitcher(
                  duration: const Duration(milliseconds: 350),
                  child: evs.isEmpty
                      ? Vazio(
                          Icons.event_available_outlined,
                          '${_quem == null ? 'Nada' : 'Nada de ${nomePessoa(_quem!)}'} marcado para ${diasNome[_dia]!.toLowerCase()}.',
                          key: ValueKey('v$_dia$_quem'),
                        )
                      : ListView.builder(
                          key: ValueKey('$_dia$_quem'),
                          padding: const EdgeInsets.fromLTRB(16, 16, 16, 160),
                          itemCount: evs.length,
                          itemBuilder: (_, k) => Entrada(ordem: k, child: _linha(evs[k], k == evs.length - 1)),
                        ),
                ),
              ),
            ],
          ),
        ),
      );
    },
  );

  Widget _filtro(String? id, String nome, Color cor, [Color texto = Colors.white]) {
    final ativo = _quem == id;
    return Padding(
      padding: const EdgeInsets.only(right: 8),
      child: ChoiceChip(
        key: Key('filtro_${id ?? 'todos'}'),
        selected: ativo,
        showCheckmark: false,
        onSelected: (_) => setState(() => _quem = id),
        selectedColor: Cor.floresta,
        backgroundColor: Colors.white,
        side: BorderSide(color: ativo ? Cor.floresta : Cor.linha),
        avatar: id == null
            ? Icon(Icons.groups_outlined, size: 18, color: ativo ? Cor.marfim : Cor.floresta)
            : CircleAvatar(
                backgroundColor: cor,
                child: Text(
                  nome.characters.first,
                  style: sans(11, cor: texto, peso: FontWeight.w700),
                ),
              ),
        label: Text(
          nome,
          style: sans(13.5, cor: ativo ? Cor.marfim : Cor.tinta, peso: FontWeight.w600),
        ),
      ),
    );
  }

  Widget _linha(Map<String, dynamic> e, bool ultimo) {
    final p = estado.pessoa(e['pessoa'] as String);
    final remedio = e['tipo'] == 'remedio';
    return IntrinsicHeight(
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          SizedBox(
            width: 54,
            child: Padding(
              padding: const EdgeInsets.only(top: 14),
              child: Text(e['inicio'] as String, style: serif(18, cor: Cor.floresta)),
            ),
          ),
          Column(
            children: [
              Container(
                margin: const EdgeInsets.only(top: 20),
                width: 12,
                height: 12,
                decoration: BoxDecoration(
                  color: corHex(p?['cor'] as String?),
                  shape: BoxShape.circle,
                  border: Border.all(color: Colors.white, width: 2),
                ),
              ),
              if (!ultimo) Expanded(child: Container(width: 2, color: Cor.linha)),
            ],
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: GestureDetector(
                onTap: remedio
                    ? null
                    : () {
                        final item = estado.rotina.where((r) => r['id'] == e['id']).firstOrNull;
                        if (item != null) _novo(item);
                      },
                onLongPress: remedio ? null : () => _remover(e),
                child: Cartao(
                  padding: 14,
                  cor: remedio ? Cor.marfim : Colors.white,
                  borda: remedio ? Cor.menta : null,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(
                            remedio ? Icons.medication_outlined : Icons.event_outlined,
                            size: 17,
                            color: Cor.floresta,
                          ),
                          const SizedBox(width: 6),
                          Expanded(
                            child: Text(e['titulo'] as String, style: sans(14.5, peso: FontWeight.w600)),
                          ),
                          Text('até ${e['fim']}', style: sans(12, cor: Cor.suave)),
                        ],
                      ),
                      const SizedBox(height: 6),
                      Etiqueta(
                        p?['nome'] as String? ?? '',
                        fundo: corHex(p?['cor'] as String?).withValues(alpha: .18),
                        cor: Cor.tinta,
                      ),
                      if ((e['detalhes'] as String).isNotEmpty) ...[
                        const SizedBox(height: 6),
                        Text(e['detalhes'] as String, style: sans(13, cor: Cor.suave, altura: 1.4)),
                      ],
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}

Widget _hora(String rotulo, String valor, ValueChanged<String> mudou) => DropdownButtonFormField(
  initialValue: valor,
  menuMaxHeight: 320,
  decoration: InputDecoration(labelText: rotulo),
  items: [for (final h in horarios()) DropdownMenuItem(value: h, child: Text(h))],
  onChanged: (v) => mudou(v!),
);

Widget seletorHora(String rotulo, String valor, ValueChanged<String> mudou) => _hora(rotulo, valor, mudou);

/// Relato por voz ou texto -> itens de rotina (IA em ia/extrair_tarefas via API).
class RelatoTela extends StatefulWidget {
  const RelatoTela({super.key});

  @override
  State<RelatoTela> createState() => _RelatoTelaState();
}

class _RelatoTelaState extends State<RelatoTela> with SingleTickerProviderStateMixin {
  final _texto = TextEditingController(
    text: !estado.demo
        ? ''
        : 'Olha, o Rafa tem fisioterapia, acho que terça… não, quarta mesmo, umas dez da manhã. '
            'E o menino tem dentista sexta às três da tarde, tem que levar a carteirinha.',
  );
  final _voz = SpeechToText();
  late final _pulso = AnimationController(vsync: this, duration: const Duration(milliseconds: 1400));
  final _gravador = AudioRecorder();
  String _extensao = 'webm';
  bool _ouvindo = false, _carregando = false, _transcrevendo = false;
  List<Map<String, dynamic>> _itens = [];
  List<String> _perguntas = [];
  final _marcados = <int>{};

  @override
  void dispose() {
    _pulso.dispose();
    _voz.stop();
    _gravador.dispose();
    super.dispose();
  }

  /// No navegador: grava o áudio e transcreve no servidor (Whisper), que funciona em qualquer navegador.
  /// No celular: reconhecimento de voz nativo do aparelho.
  Future<void> _microfone() async {
    if (!kIsWeb) return _microfoneNativo();
    if (_transcrevendo) return;
    if (_ouvindo) {
      _pulso.stop();
      setState(() {
        _ouvindo = false;
        _transcrevendo = true;
      });
      try {
        final url = await _gravador.stop();
        if (url == null) throw Exception('sem áudio');
        final texto = (await Api.transcrever(await XFile(url).readAsBytes(), 'relato.$_extensao')).trim();
        if (!mounted) return;
        if (texto.isEmpty) {
          aviso(context, 'Não entendi o áudio. Tente de novo, falando mais perto do microfone.');
        } else {
          final base = _texto.text.trim();
          _texto.text = base.isEmpty ? texto : '$base $texto';
        }
      } catch (_) {
        if (mounted) aviso(context, 'Não consegui transcrever o áudio. Confira o servidor ou escreva o relato.');
      }
      if (mounted) setState(() => _transcrevendo = false);
      return;
    }
    try {
      if (!await _gravador.hasPermission()) {
        if (mounted) aviso(context, 'Permita o uso do microfone no navegador para gravar.');
        return;
      }
      var encoder = AudioEncoder.wav;
      _extensao = 'wav';
      for (final (e, ext) in [(AudioEncoder.opus, 'webm'), (AudioEncoder.aacLc, 'm4a')]) {
        if (await _gravador.isEncoderSupported(e)) {
          encoder = e;
          _extensao = ext;
          break;
        }
      }
      await _gravador.start(RecordConfig(encoder: encoder, numChannels: 1), path: '');
    } catch (_) {
      if (mounted) aviso(context, 'Não consegui acessar o microfone. Escreva o relato.');
      return;
    }
    if (!mounted) return;
    setState(() => _ouvindo = true);
    _pulso.repeat();
  }

  Future<void> _microfoneNativo() async {
    if (_ouvindo) {
      await _voz.stop();
      _pulso.stop();
      return setState(() => _ouvindo = false);
    }
    final ok = await _voz
        .initialize(
          onStatus: (s) {
            if (s == 'done' || s == 'notListening') {
              _pulso.stop();
              if (mounted) setState(() => _ouvindo = false);
            }
          },
        )
        .catchError((_) => false);
    if (!mounted) return;
    if (!ok) return aviso(context, 'Reconhecimento de voz indisponível aqui. Escreva o relato.');
    final base = _texto.text.trim().isEmpty ? '' : '${_texto.text.trim()} ';
    setState(() => _ouvindo = true);
    _pulso.repeat();
    await _voz.listen(
      listenOptions: SpeechListenOptions(partialResults: true, localeId: kIsWeb ? 'pt-BR' : 'pt_BR'),
      onResult: (r) => setState(() => _texto.text = base + r.recognizedWords),
    );
  }

  Future<void> _organizar() async {
    setState(() => _carregando = true);
    try {
      final r = await Api.extrair(_texto.text);
      _itens = (r['itens'] as List).cast<Map<String, dynamic>>();
      _perguntas = textos(r['perguntas']);
      if (r['fonte'] == 'leitor' && mounted) {
        aviso(
          context,
          'IA indisponível agora: usei o leitor simples. Confira antes de adicionar.',
        );
      }
      if (_itens.isEmpty && _perguntas.isEmpty && mounted) {
        aviso(context, 'Não achei dia e horário no relato. Tente algo como "terça às 14h dentista da minha mãe".');
      }
      _marcados
        ..clear()
        ..addAll(List.generate(_itens.length, (i) => i));
    } catch (_) {
      if (mounted) aviso(context, Api.offline);
    }
    if (mounted) setState(() => _carregando = false);
  }

  void _adicionar() {
    for (final i in _marcados) {
      final it = _itens[i];
      estado.rotina.add({
        'id': estado.novoId('r', estado.rotina),
        'pessoa': it['pessoa'],
        'titulo': it['titulo'],
        'dias': it['dias'],
        'inicio': it['inicio'],
        'fim': it['fim'],
        'detalhes': it['detalhes'],
      });
    }
    estado.salvar();
    aviso(context, '${_marcados.length} ${_marcados.length == 1 ? 'item entrou' : 'itens entraram'} na rotina.');
    Navigator.of(context).pop();
  }

  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('Conte a rotina')),
    body: ListView(
      padding: const EdgeInsets.fromLTRB(20, 4, 20, 32),
      children: [
        Entrada(
          child: Text(
            'Fale do seu jeito, como num áudio de WhatsApp. A IA organiza em horários e você confere.',
            style: sans(14.5, cor: Cor.suave, altura: 1.45),
          ),
        ),
        const SizedBox(height: 22),
        Center(
          child: GestureDetector(
            onTap: _microfone,
            child: SizedBox(
              width: 170,
              height: 170,
              child: AnimatedBuilder(
                animation: _pulso,
                builder: (_, _) => Stack(
                  alignment: Alignment.center,
                  children: [
                    if (_ouvindo)
                      for (final a in [0.0, .5])
                        Builder(
                          builder: (_) {
                            final v = (_pulso.value + a) % 1;
                            return Container(
                              width: 96 + 74 * v,
                              height: 96 + 74 * v,
                              decoration: BoxDecoration(
                                shape: BoxShape.circle,
                                color: Cor.menta.withValues(alpha: .6 * (1 - v)),
                              ),
                            );
                          },
                        ),
                    AnimatedContainer(
                      duration: const Duration(milliseconds: 300),
                      width: 96,
                      height: 96,
                      decoration: BoxDecoration(
                        color: _ouvindo ? Cor.florestaEscura : Cor.floresta,
                        shape: BoxShape.circle,
                        boxShadow: [
                          BoxShadow(
                            color: Cor.floresta.withValues(alpha: .3),
                            blurRadius: 24,
                            offset: const Offset(0, 8),
                          ),
                        ],
                      ),
                      child: Icon(_ouvindo ? Icons.stop_rounded : Icons.mic_rounded, color: Cor.marfim, size: 42),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
        Center(
          child: AnimatedSwitcher(
            duration: const Duration(milliseconds: 250),
            child: Text(
              _ouvindo
                  ? 'Gravando… toque para parar'
                  : _transcrevendo
                  ? 'Transcrevendo o áudio…'
                  : 'Toque para falar',
              key: ValueKey('$_ouvindo$_transcrevendo'),
              style: sans(13.5, cor: Cor.floresta, peso: FontWeight.w600),
            ),
          ),
        ),
        const SizedBox(height: 18),
        TextField(
          controller: _texto,
          maxLines: 5,
          decoration: const InputDecoration(labelText: 'Relato'),
        ),
        const SizedBox(height: 14),
        FilledButton.icon(
          onPressed: _carregando ? null : _organizar,
          icon: _carregando
              ? const SizedBox(
                  width: 18,
                  height: 18,
                  child: CircularProgressIndicator(strokeWidth: 2, color: Cor.marfim),
                )
              : const Icon(Icons.auto_awesome),
          label: Text(_carregando ? 'Organizando…' : 'Organizar com IA'),
        ),
        AnimatedSize(
          duration: const Duration(milliseconds: 400),
          curve: Curves.easeOutCubic,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              if (_itens.isNotEmpty) const Rotulo('O que a IA entendeu'),
              for (final (k, it) in _itens.indexed)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Entrada(
                    ordem: k,
                    child: Cartao(
                      padding: 12,
                      onTap: () => setState(() => _marcados.contains(k) ? _marcados.remove(k) : _marcados.add(k)),
                      borda: _marcados.contains(k) ? Cor.floresta : null,
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Checkbox(
                            value: _marcados.contains(k),
                            activeColor: Cor.floresta,
                            onChanged: (v) => setState(() => v! ? _marcados.add(k) : _marcados.remove(k)),
                          ),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(it['titulo'] as String, style: sans(14.5, peso: FontWeight.w600)),
                                const SizedBox(height: 3),
                                Text(
                                  '${nomePessoa(it['pessoa'] as String)} · ${textos(it['dias']).map((d) => diasNome[d]).join(', ')} · ${it['inicio']}–${it['fim']}',
                                  style: sans(12.5, cor: Cor.floresta),
                                ),
                                if ((it['origem'] as String? ?? '').isNotEmpty)
                                  Padding(
                                    padding: const EdgeInsets.only(top: 6),
                                    child: Text(
                                      '“${it['origem']}”',
                                      style: sans(12.5, cor: Cor.suave).copyWith(fontStyle: FontStyle.italic),
                                    ),
                                  ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),
              for (final q in _perguntas)
                Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Cartao(
                    cor: Cor.mentaClara,
                    borda: Cor.mentaClara,
                    padding: 14,
                    child: Row(
                      children: [
                        const Icon(Icons.help_outline, color: Cor.floresta, size: 20),
                        const SizedBox(width: 10),
                        Expanded(
                          child: Text(q, style: sans(13.5, cor: Cor.floresta)),
                        ),
                      ],
                    ),
                  ),
                ),
              if (_itens.isNotEmpty)
                FilledButton(
                  onPressed: _marcados.isEmpty ? null : _adicionar,
                  child: Text('Adicionar ${_marcados.length} à rotina'),
                ),
            ],
          ),
        ),
      ],
    ),
  );
}
