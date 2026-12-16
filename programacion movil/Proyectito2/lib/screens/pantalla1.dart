import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:proyectito2/providers/nombre_provider.dart';

class Pantalla1 extends ConsumerWidget {
  const Pantalla1({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Text('1'),
            Text(ref.watch(nombreProvider)),
            ElevatedButton(
              onPressed: () => context.go('/pantalla2'),
              child: const Text('Siguiente'),
            ),
          ],
        ),
      ),
    );
  }
}
