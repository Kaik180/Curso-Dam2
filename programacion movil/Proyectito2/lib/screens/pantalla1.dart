import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:proyectito2/providers/nombre_provider.dart';
import 'package:proyectito2/widgets/botones_navegacion.dart';

class Pantalla1 extends ConsumerWidget {
  const Pantalla1({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final nombre = ref.watch(nombreProvider);

    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 1')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Text('1', style: TextStyle(fontSize: 96)),
            Text(nombre, style: const TextStyle(fontSize: 24)),
          ],
        ),
      ),
      bottomNavigationBar: const BotonesNavegacion(),
    );
  }
}
