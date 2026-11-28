import 'package:material_ui/material_ui.dart';

import '../estado.dart';
import '../tema.dart';
import '../widgets.dart';

class Acesso extends StatefulWidget {
  const Acesso({super.key, required this.criar});
  final bool criar;

  @override
  State<Acesso> createState() => _AcessoState();
}

class _AcessoState extends State<Acesso> {
  late bool _criar = widget.criar;
  final _nome = TextEditingController(), _email = TextEditingController(), _tel = TextEditingController();
  final _senha = TextEditingController(), _senha2 = TextEditingController();
  bool _exemplo = true, _lgpd = false;
  String? _erro;

  void _pronto(String? erro) {
    if (erro != null) return setState(() => _erro = erro);
    Navigator.of(context).popUntil((r) => r.isFirst);
  }

  void _enviar() {
    if (!_criar) return _pronto(estado.entrar(_email.text, _senha.text));
    if (_senha.text != _senha2.text) return setState(() => _erro = 'As senhas não são iguais.');
    if (!_lgpd) return setState(() => _erro = 'Para continuar, aceite o uso dos dados de saúde.');
    _pronto(
      estado.criarConta(
        nome: _nome.text,
        email: _email.text,
        telefone: _tel.text,
        senha: _senha.text,
        exemplo: _exemplo,
      ),
    );
  }

  Widget _campo(
    TextEditingController c,
    String rotulo,
    IconData icone, {
    bool oculto = false,
    TextInputType? teclado,
    String? chave,
  }) => Padding(
    padding: const EdgeInsets.only(bottom: 12),
    child: TextField(
      key: chave == null ? null : Key(chave),
      controller: c,
      obscureText: oculto,
      keyboardType: teclado,
      style: sans(15),
      decoration: InputDecoration(
        hintText: rotulo,
        prefixIcon: Icon(icone, color: Cor.suave, size: 20),
        fillColor: Cor.marfim,
        border: OutlineInputBorder(borderRadius: BorderRadius.circular(99), borderSide: BorderSide.none),
        enabledBorder: OutlineInputBorder(borderRadius: BorderRadius.circular(99), borderSide: BorderSide.none),
        focusedBorder: OutlineInputBorder(
          borderRadius: BorderRadius.circular(99),
          borderSide: const BorderSide(color: Cor.menta, width: 2),
        ),
      ),
    ),
  );

  Widget _aba(String texto, bool ativa, VoidCallback onTap) => Expanded(
    child: GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 300),
        curve: Curves.easeOutCubic,
        padding: const EdgeInsets.symmetric(vertical: 12),
        decoration: BoxDecoration(
          color: ativa ? Cor.menta : Colors.transparent,
          borderRadius: BorderRadius.circular(99),
        ),
        child: Text(
          texto,
          textAlign: TextAlign.center,
          style: sans(14.5, cor: ativa ? Cor.florestaEscura : Cor.menta, peso: FontWeight.w600),
        ),
      ),
    ),
  );

  @override
  Widget build(BuildContext context) {
    final form = Column(
      key: ValueKey(_criar),
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Text(_criar ? 'Crie sua conta' : 'Que bom te ver', style: serif(30, cor: Cor.marfim)),
        const SizedBox(height: 4),
        Text(
          _criar ? 'Só você, a cuidadora, tem cadastro.' : 'Entre para ver quem você cuida.',
          style: sans(13.5, cor: Cor.menta),
        ),
        const SizedBox(height: 18),
        if (_criar) _campo(_nome, 'Seu nome', Icons.person_outline, chave: 'nome'),
        _campo(_email, 'E-mail', Icons.mail_outline, teclado: TextInputType.emailAddress, chave: 'email'),
        if (_criar) _campo(_tel, 'WhatsApp com DDD', Icons.phone_outlined, teclado: TextInputType.phone, chave: 'tel'),
        _campo(_senha, 'Senha', Icons.lock_outline, oculto: true, chave: 'senha'),
        if (_criar) _campo(_senha2, 'Repita a senha', Icons.lock_outline, oculto: true, chave: 'senha2'),
        if (_criar) ...[
          SwitchListTile(
            value: _exemplo,
            onChanged: (v) => setState(() => _exemplo = v),
            contentPadding: EdgeInsets.zero,
            activeThumbColor: Cor.menta,
            title: Text('Começar com dados de exemplo', style: sans(14, cor: Cor.marfim)),
          ),
          CheckboxListTile(
            key: const Key('lgpd'),
            value: _lgpd,
            onChanged: (v) => setState(() => _lgpd = v ?? false),
            contentPadding: EdgeInsets.zero,
            controlAffinity: ListTileControlAffinity.leading,
            activeColor: Cor.menta,
            checkColor: Cor.florestaEscura,
            side: const BorderSide(color: Cor.menta),
            title: Text(
              'Autorizo guardar dados de saúde de quem eu cuido para organizar o cuidado (LGPD).',
              style: sans(12.5, cor: Cor.menta, altura: 1.4),
            ),
          ),
        ],
        AnimatedSize(
          duration: const Duration(milliseconds: 250),
          child: _erro == null
              ? const SizedBox(width: double.infinity)
              : Padding(
                  padding: const EdgeInsets.only(bottom: 10),
                  child: Text(
                    _erro!,
                    style: sans(13.5, cor: const Color(0xFFF2C4C0), peso: FontWeight.w600),
                  ),
                ),
        ),
        const SizedBox(height: 4),
        FilledButton(
          key: const Key('enviar'),
          onPressed: _enviar,
          style: FilledButton.styleFrom(backgroundColor: Cor.menta, foregroundColor: Cor.florestaEscura),
          child: Text(_criar ? 'Criar conta' : 'Entrar'),
        ),
        const SizedBox(height: 6),
        TextButton(
          onPressed: () {
            estado.verDemo();
            Navigator.of(context).popUntil((r) => r.isFirst);
          },
          style: TextButton.styleFrom(foregroundColor: Cor.menta),
          child: const Text('Ver a demonstração com a Marina'),
        ),
      ],
    );

    return Scaffold(
      backgroundColor: Cor.floresta,
      body: Stack(
        children: [
          Positioned(top: -70, right: -60, child: _circulo(220, .07)),
          Positioned(bottom: 80, left: -90, child: _circulo(260, .05)),
          SafeArea(
            child: SingleChildScrollView(
              padding: const EdgeInsets.fromLTRB(18, 4, 18, 24),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Align(
                    alignment: Alignment.centerLeft,
                    child: IconButton(
                      onPressed: () => Navigator.of(context).pop(),
                      icon: const Icon(Icons.arrow_back, color: Cor.marfim),
                    ),
                  ),
                  Entrada(
                    child: Container(
                      padding: const EdgeInsets.fromLTRB(20, 18, 20, 0),
                      decoration: BoxDecoration(color: Cor.marfim, borderRadius: BorderRadius.circular(28)),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.end,
                        children: [
                          Expanded(
                            child: Padding(
                              padding: const EdgeInsets.only(bottom: 22),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  const Marca(tamanho: 24),
                                  const SizedBox(height: 10),
                                  Text('Você não precisa cuidar sozinha.', style: serif(24)),
                                ],
                              ),
                            ),
                          ),
                          Flutua(child: Image.asset('assets/cuidado.png', height: 150)),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 14),
                  Entrada(
                    ordem: 1,
                    child: Container(
                      padding: const EdgeInsets.all(22),
                      decoration: BoxDecoration(color: Cor.florestaEscura, borderRadius: BorderRadius.circular(28)),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Container(
                            padding: const EdgeInsets.all(4),
                            decoration: BoxDecoration(
                              border: Border.all(color: Cor.menta.withValues(alpha: .4)),
                              borderRadius: BorderRadius.circular(99),
                            ),
                            child: Row(
                              children: [
                                _aba(
                                  'Entrar',
                                  !_criar,
                                  () => setState(() {
                                    _criar = false;
                                    _erro = null;
                                  }),
                                ),
                                _aba(
                                  'Criar conta',
                                  _criar,
                                  () => setState(() {
                                    _criar = true;
                                    _erro = null;
                                  }),
                                ),
                              ],
                            ),
                          ),
                          const SizedBox(height: 20),
                          AnimatedSwitcher(
                            duration: const Duration(milliseconds: 350),
                            transitionBuilder: (c, a) => FadeTransition(
                              opacity: a,
                              child: SizeTransition(sizeFactor: a, alignment: Alignment.topCenter, child: c),
                            ),
                            child: form,
                          ),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _circulo(double t, double a) => Container(
    width: t,
    height: t,
    decoration: BoxDecoration(
      shape: BoxShape.circle,
      color: Cor.menta.withValues(alpha: a),
    ),
  );
}
