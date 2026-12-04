import 'package:flutter_riverpod/flutter_riverpod.dart';

// Notifier del contador
class CounterNotifier extends Notifier<int> {
  @override
  int build() {
    return 0;
  }

  void increment() => state++;
  void decrement() => state--;
  void reset() => state = 0;
}

final counterProvider = NotifierProvider<CounterNotifier, int>(
  CounterNotifier.new,
);

// Notifier del texto
class TextoNotifier extends Notifier<String> {
  @override
  String build() => '';

  void changeText(String texto) {
    state = texto;
  }
}

final textoProvider = NotifierProvider<TextoNotifier, String>(
  TextoNotifier.new,
);
