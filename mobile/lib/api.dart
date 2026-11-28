import 'dart:convert';

import 'package:http/http.dart' as http;

import 'estado.dart';

/// Chamadas à API em Python (api/main.py), que usa ia/, logica/ e o guia de app/.
class Api {
  static const offline = 'Não consegui falar com o servidor do cuidAI. Confira o endereço em Perfil.';

  static Future<dynamic> _post(String caminho, Map<String, dynamic> corpo, {bool texto = false}) async {
    final r = await http
        .post(
          Uri.parse('${estado.apiUrl}$caminho'),
          headers: {'Content-Type': 'application/json'},
          body: jsonEncode({'dados': estado.dados, ...corpo}),
        )
        .timeout(const Duration(seconds: 45));
    if (r.statusCode != 200) throw Exception('Erro ${r.statusCode}');
    final txt = utf8.decode(r.bodyBytes);
    return texto ? txt : jsonDecode(txt);
  }

  static Future<Map<String, dynamic>> carga() async => (await _post('/carga', {})) as Map<String, dynamic>;
  static Future<Map<String, dynamic>> guia(Map<String, dynamic> sub) async =>
      (await _post('/guia', {'sub': sub})) as Map<String, dynamic>;
  static Future<Map<String, dynamic>> testarGuia(Map<String, dynamic> sub) async =>
      (await _post('/testar_guia', {'sub': sub})) as Map<String, dynamic>;
  static Future<Map<String, dynamic>> responderLacuna(Map<String, dynamic> sub, int indice, String resposta) async =>
      (await _post('/responder_lacuna', {'sub': sub, 'indice': indice, 'resposta': resposta})) as Map<String, dynamic>;
  static Future<String> perguntar(Map<String, dynamic> sub, String pergunta) async =>
      ((await _post('/perguntar', {'sub': sub, 'pergunta': pergunta})) as Map)['resposta'] as String;
  static Future<Map<String, dynamic>> extrair(String relato) async =>
      (await _post('/extrair', {'relato': relato})) as Map<String, dynamic>;
  static Future<String> transcrever(List<int> audio, String nome) async {
    final req = http.MultipartRequest('POST', Uri.parse('${estado.apiUrl}/transcrever'))
      ..files.add(http.MultipartFile.fromBytes('audio', audio, filename: nome));
    final r = await http.Response.fromStream(await req.send().timeout(const Duration(seconds: 120)));
    if (r.statusCode != 200) throw Exception('Erro ${r.statusCode}');
    return (jsonDecode(utf8.decode(r.bodyBytes)) as Map)['texto'] as String;
  }

  static Future<String> ics() async => (await _post('/ics', {}, texto: true)) as String;
}
