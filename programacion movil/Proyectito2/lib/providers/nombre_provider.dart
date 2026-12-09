import 'package:flutter_riverpod/flutter_riverpod.dart';

// El nombre comienza vacío
class NombreNotifier extends Notifier<String> {
  @override
  String build() => '';

  void cambiar(String nombre) => state = nombre;
}

final nombreProvider =
    NotifierProvider<NombreNotifier, String>(NombreNotifier.new);
