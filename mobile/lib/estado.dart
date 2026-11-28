import 'dart:convert';
import 'dart:math';

import 'package:crypto/crypto.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter/services.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Estado do app. Só a cuidadora tem conta; tudo que ela cadastra mora em `dados`,
/// no mesmo formato do front web (app/estado.py), e vai inteiro para a API.
/// Contas e dados ficam no próprio aparelho (demo, não é login de produção).

const dias = ['seg', 'ter', 'qua', 'qui', 'sex', 'sab', 'dom'];
const diasNome = {
  'seg': 'Segunda',
  'ter': 'Terça',
  'qua': 'Quarta',
  'qui': 'Quinta',
  'sex': 'Sexta',
  'sab': 'Sábado',
  'dom': 'Domingo',
};
const coresPessoa = [
  ['#0F5132', '#FAF9F4'],
  ['#B7D9C1', '#0F3D26'],
  ['#D6D3C8', '#2A2A24'],
  ['#5E8C6A', '#FAF9F4'],
];

String hoje() => dias[DateTime.now().weekday - 1];
String dataHoje() => DateTime.now().toIso8601String().substring(0, 10);
int minutos(String h) {
  final p = h.split(':');
  return int.parse(p[0]) * 60 + int.parse(p[1]);
}

String hhmm(int t) => '${(t ~/ 60).toString().padLeft(2, '0')}:${(t % 60).toString().padLeft(2, '0')}';
String primeiro(String nome) => nome.trim().split(' ').first;
List<String> textos(dynamic lista) => [for (final x in (lista as List? ?? [])) x.toString()];

final estado = Estado();
final abaAtual = ValueNotifier<int>(0);

/// Escala da quinta que o João cobre na demonstração (WhatsApp simulado).
/// Os detalhes são as respostas da Marina às lacunas do guia; nada aqui é orientação médica.
const escalaJoao = [
  {
    'hora': '07:30',
    'titulo': 'Buscar o José em casa',
    'detalhe': 'A chave reserva fica com a vizinha do 12. Ele já sabe que você vem.',
  },
  {
    'hora': '08:00',
    'titulo': 'Levar o José ao exame de sangue',
    'detalhe':
        'Laboratório Vida, Rua das Flores, 120. Ele está em jejum desde a meia-noite (só água). '
        'Leve o pedido médico e o cartão do SUS.',
    'pergunta': 'Onde estão o pedido e o cartão?',
    'resposta': 'Na gaveta da cozinha, a primeira de cima. A Marina deixou os dois juntos num envelope.',
  },
  {
    'hora': '09:30',
    'titulo': 'Dar o café da manhã ao José',
    'detalhe': 'Só depois da coleta. Os remédios da manhã vêm logo depois do café, como está na ficha.',
    'pergunta': 'Ele pode tomar dipirona se tiver dor?',
    'resposta': 'Não. Na ficha, o José é alérgico a dipirona. Se ele sentir dor, ligue para a Marina antes de dar qualquer remédio.',
  },
  {
    'hora': '12:00',
    'titulo': 'Esquentar o almoço do José',
    'detalhe': 'A marmita está na geladeira, já sem sal. Dois minutos no micro-ondas.',
  },
  {
    'hora': '17:00',
    'titulo': 'Fazer a caminhada curta com o José',
    'detalhe': 'Com o andador, na rua de casa, uns 15 minutos.',
  },
];

class Estado extends ChangeNotifier {
  Map<String, dynamic>? usuario;
  Map<String, dynamic> dados = {};
  Map<String, dynamic> _demo = {};
  late SharedPreferences _prefs;
  String apiUrl = '';

  /// Andamento da escala do João (só na demonstração): pendente, feito ou nao.
  List<String> escala = List.filled(escalaJoao.length, 'pendente');

  bool get demo => usuario?['demo'] == true;
  Map<String, dynamic> get cuidadora => dados['cuidadora'] as Map<String, dynamic>;
  List<Map<String, dynamic>> _lista(String k) => (dados[k] as List).cast<Map<String, dynamic>>();
  List<Map<String, dynamic>> get pessoas => _lista('pessoas');
  List<Map<String, dynamic>> get rotina => _lista('rotina');
  List<Map<String, dynamic>> get contatos => _lista('contatos');
  List<Map<String, dynamic>> get substituicoes => _lista('substituicoes');

  Future<void> iniciar() async {
    _prefs = await SharedPreferences.getInstance();
    _demo = jsonDecode(await rootBundle.loadString('assets/demo.json')) as Map<String, dynamic>;
    apiUrl = _prefs.getString('api_url') ?? apiPadrao();
    final email = _prefs.getString('sessao');
    final conta = email == null ? null : _contas()[email];
    if (conta != null) _abrir(email!, conta as Map<String, dynamic>);
  }

  static String apiPadrao() {
    if (kIsWeb) return '${Uri.base.origin}/api';
    if (defaultTargetPlatform == TargetPlatform.android) return 'http://10.0.2.2:8000/api';
    return 'http://localhost:8000/api';
  }

  void definirApi(String url) {
    apiUrl = url.trim().replaceAll(RegExp(r'/+$'), '');
    _prefs.setString('api_url', apiUrl);
    notifyListeners();
  }

  Map<String, dynamic> _contas() => jsonDecode(_prefs.getString('contas') ?? '{}') as Map<String, dynamic>;
  String _hash(String sal, String senha) => sha256.convert(utf8.encode('$sal:$senha')).toString();
  Map<String, dynamic> _copiaDemo() => jsonDecode(jsonEncode(_demo)) as Map<String, dynamic>;

  void _abrir(String email, Map<String, dynamic> conta) {
    usuario = {'email': email, 'nome': conta['nome'], 'telefone': conta['telefone']};
    final salvo = _prefs.getString('dados_$email');
    dados = salvo == null ? _copiaDemo() : jsonDecode(salvo) as Map<String, dynamic>;
    _prefs.setString('sessao', email);
    notifyListeners();
  }

  String? criarConta({
    required String nome,
    required String email,
    required String telefone,
    required String senha,
    required bool exemplo,
  }) {
    email = email.trim().toLowerCase();
    if (nome.trim().isEmpty) return 'Informe seu nome.';
    if (!RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(email)) return 'E-mail inválido.';
    if (senha.length < 6) return 'A senha precisa de pelo menos 6 caracteres.';
    final contas = _contas();
    if (contas.containsKey(email)) return 'Já existe uma conta com esse e-mail.';
    final sal = base64Url.encode(List.generate(16, (_) => Random.secure().nextInt(256)));
    final tel = telefone.replaceAll(RegExp(r'\D'), '');
    final conta = {'nome': nome.trim(), 'telefone': tel, 'sal': sal, 'hash': _hash(sal, senha)};
    contas[email] = conta;
    _prefs.setString('contas', jsonEncode(contas));
    final d = exemplo
        ? _copiaDemo()
        : <String, dynamic>{
            'cuidadora': <String, dynamic>{},
            'pessoas': [],
            'rotina': [],
            'contatos': [],
            'substituicoes': [],
            'notificacoes': {'remedios': true, 'compromissos': true, 'resumo': false},
            'dados_hoje': [],
          };
    (d['cuidadora'] as Map<String, dynamic>).addAll({'nome': nome.trim(), 'telefone': tel});
    _prefs.setString('dados_$email', jsonEncode(d));
    _abrir(email, conta);
    return null;
  }

  String? entrar(String email, String senha) {
    email = email.trim().toLowerCase();
    final conta = _contas()[email] as Map<String, dynamic>?;
    if (conta == null || conta['hash'] != _hash(conta['sal'] as String, senha)) return 'E-mail ou senha incorretos.';
    _abrir(email, conta);
    return null;
  }

  void verDemo() {
    usuario = {'nome': 'Marina Souza', 'demo': true};
    dados = _copiaDemo();
    escala = List.filled(escalaJoao.length, 'pendente');
    notifyListeners();
  }

  void sair() {
    usuario = null;
    _prefs.remove('sessao');
    abaAtual.value = 0;
    notifyListeners();
  }

  void marcarEscala(int i, String status) {
    escala[i] = status;
    notifyListeners();
  }

  void reiniciarEscala() {
    escala = List.filled(escalaJoao.length, 'pendente');
    notifyListeners();
  }

  void salvar() {
    final email = usuario?['email'];
    if (!demo && email != null) _prefs.setString('dados_$email', jsonEncode(dados));
    notifyListeners();
  }

  void resetar() {
    final nome = cuidadora['nome'], tel = cuidadora['telefone'];
    dados = _copiaDemo();
    if (!demo) cuidadora.addAll({'nome': nome, 'telefone': tel});
    salvar();
  }

  static const exemploId = 'exemplo_jose';

  /// José da demonstração, mostrado como modelo nas contas novas (só leitura, não entra nos dados).
  Map<String, dynamic> get exemplo {
    final jose = (_copiaDemo()['pessoas'] as List).cast<Map<String, dynamic>>().firstWhere((p) => p['id'] == 'jose');
    return {...jose, 'id': exemploId};
  }

  List<Map<String, dynamic>> get rotinaExemplo => [
    for (final r in (_copiaDemo()['rotina'] as List).cast<Map<String, dynamic>>())
      if (r['pessoa'] == 'jose') {...r, 'pessoa': exemploId},
  ];

  Map<String, dynamic>? pessoa(String? id) {
    if (id == exemploId) return exemplo;
    for (final p in pessoas) {
      if (p['id'] == id) return p;
    }
    return null;
  }

  String novoId(String prefixo, List<Map<String, dynamic>> itens) {
    final usados = itens.map((i) => i['id']).toSet();
    var n = itens.length + 1;
    while (usados.contains('$prefixo$n')) {
      n++;
    }
    return '$prefixo$n';
  }

  /// Rotina + remédios (agrupados por pessoa e horário), igual a app/agenda.py.
  List<Map<String, dynamic>> eventos({String? dia}) {
    final evs = <Map<String, dynamic>>[];
    for (final r in rotina) {
      for (final d in textos(r['dias'])) {
        evs.add({
          'dia': d,
          'inicio': r['inicio'],
          'fim': r['fim'],
          'titulo': r['titulo'],
          'pessoa': r['pessoa'],
          'tipo': 'rotina',
          'detalhes': r['detalhes'] ?? '',
          'id': r['id'],
        });
      }
    }
    for (final p in pessoas) {
      final porHora = <String, List<Map<String, dynamic>>>{};
      for (final rem in (p['remedios'] as List).cast<Map<String, dynamic>>()) {
        for (final h in textos(rem['horarios'])) {
          porHora.putIfAbsent(h, () => []).add(rem);
        }
      }
      porHora.forEach((h, rems) {
        for (final d in dias) {
          evs.add({
            'dia': d,
            'inicio': h,
            'fim': hhmm(minutos(h) + 20),
            'titulo': 'Remédios: ${rems.map((r) => (r['nome'] as String).split(' ').first).join(', ')}',
            'pessoa': p['id'],
            'tipo': 'remedio',
            'detalhes': rems.map((r) => '${r['nome']}: ${r['dose']}').join('; '),
          });
        }
      });
    }
    final lista = dia == null ? evs : evs.where((e) => e['dia'] == dia).toList();
    lista.sort((a, b) {
      final c = dias.indexOf(a['dia'] as String).compareTo(dias.indexOf(b['dia'] as String));
      return c != 0 ? c : (a['inicio'] as String).compareTo(b['inicio'] as String);
    });
    return lista;
  }

  int get dosesPorDia => pessoas.fold(
    0,
    (s, p) => s + (p['remedios'] as List).fold<int>(0, (t, r) => t + textos((r as Map)['horarios']).length),
  );

  String fichaTexto(Map<String, dynamic> p) {
    final b = StringBuffer()
      ..writeln('FICHA DE CUIDADO: ${p['nome']}')
      ..writeln('${p['relacao']} de ${cuidadora['nome']} · ${p['idade']} anos')
      ..writeln();
    void secao(String titulo, Iterable<String> itens) {
      if (itens.isEmpty) return;
      b.writeln(titulo.toUpperCase());
      for (final i in itens) {
        b.writeln('• $i');
      }
      b.writeln();
    }

    secao('Condições', textos(p['condicoes']));
    secao('Alergias', textos(p['alergias']));
    secao('Remédios', [
      for (final r in (p['remedios'] as List).cast<Map<String, dynamic>>())
        '${r['nome']}, ${r['dose']} (${textos(r['horarios']).isEmpty ? 'só quando precisar' : textos(r['horarios']).join(', ')}). ${r['como']}',
    ]);
    secao('Rotina', [
      for (final r in rotina.where((r) => r['pessoa'] == p['id']))
        '${r['titulo']}: ${textos(r['dias']).map((d) => diasNome[d]).join(', ')}, ${r['inicio']}–${r['fim']}. ${r['detalhes'] ?? ''}',
    ]);
    secao('Cuidados importantes', textos(p['cuidados']));
    for (final s in (p['ficha'] as List? ?? []).cast<Map<String, dynamic>>()) {
      secao(s['titulo'] as String, textos(s['itens']));
    }
    secao('Contatos', [
      for (final c in (p['contatos'] as List).cast<Map<String, dynamic>>()) '${c['nome']}: ${c['telefone']}',
    ]);
    b.writeln('Gerado pelo cuidAI.');
    return b.toString();
  }
}
