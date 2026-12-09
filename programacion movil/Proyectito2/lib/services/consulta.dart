int _numero = 0;

// Simula una consulta asíncrona que devuelve un String cada vez
Future<String> consulta() async {
  await Future.delayed(const Duration(seconds: 1));
  _numero++;
  return 'Elemento $_numero';
}
