import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:unit3_activities_app/unit4/act02_riverpod/providers.dart';

// UNIT 04 - Flutter avanzado resumido 3.1 y 3.2 (Riverpod)
// ACTIVIDAD: App con tres pantallas. En la segunda se introduce un texto con
// un TextField y en la tercera hay un contador. En la primera aparece el
// resultado del conteo y el texto. Usa ConsumerWidget y ConsumerStatefulWidget.

// Pantalla 1: ConsumerWidget que muestra el contador y el texto
class RiverpodScreen1 extends ConsumerWidget {
  const RiverpodScreen1({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final count = ref.watch(counterProvider);
    final texto = ref.watch(textoProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 1')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text('Contador: $count'),
            Text('Texto: ${(texto != "") ? texto : "desconocido"}'),
            ElevatedButton(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const RiverpodScreen2()),
                );
              },
              child: const Text('Ir a la pantalla 2 (texto)'),
            ),
            ElevatedButton(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const RiverpodScreen3()),
                );
              },
              child: const Text('Ir a la pantalla 3 (contador)'),
            ),
          ],
        ),
      ),
    );
  }
}

// Pantalla 2: ConsumerStatefulWidget con el TextField
class RiverpodScreen2 extends ConsumerStatefulWidget {
  const RiverpodScreen2({super.key});

  @override
  ConsumerState<RiverpodScreen2> createState() => _RiverpodScreen2State();
}

class _RiverpodScreen2State extends ConsumerState<RiverpodScreen2> {
  final _textController = TextEditingController();

  @override
  void dispose() {
    _textController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 2')),
      body: Column(
        children: [
          TextField(controller: _textController),
          FilledButton(
            onPressed: () {
              ref
                  .read(textoProvider.notifier)
                  .changeText(_textController.text.trim());
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );
  }
}

// Pantalla 3: ConsumerWidget con el contador
class RiverpodScreen3 extends ConsumerWidget {
  const RiverpodScreen3({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final count = ref.watch(counterProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 3')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text('Counter: $count'),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                ElevatedButton(
                  onPressed: () => ref.read(counterProvider.notifier).increment(),
                  child: const Text("+"),
                ),
                ElevatedButton(
                  onPressed: () => ref.read(counterProvider.notifier).decrement(),
                  child: const Text("-"),
                ),
                ElevatedButton(
                  onPressed: () => ref.read(counterProvider.notifier).reset(),
                  child: const Text("0"),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
