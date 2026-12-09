import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:proyectito2/providers/elementos_provider.dart';
import 'package:proyectito2/services/consulta.dart';

class Pantalla3 extends ConsumerStatefulWidget {
  const Pantalla3({super.key});

  @override
  ConsumerState<Pantalla3> createState() => _Pantalla3State();
}

class _Pantalla3State extends ConsumerState<Pantalla3> {
  final List<Future<String>> _futuros = [];

  @override
  Widget build(BuildContext context) {
    final elementos = ref.watch(elementosProvider).value ?? [];

    return Scaffold(
      body: Center(
        child: SingleChildScrollView(
          child: Column(
            children: [
              const Text('3'),
              // Con provider asíncrono
              ElevatedButton(
                onPressed: ref.read(elementosProvider.notifier).anadir,
                child: const Text('Añadir con Provider'),
              ),
              for (final elemento in elementos) Text(elemento),
              // Con FutureBuilder
              ElevatedButton(
                onPressed: () => setState(() => _futuros.add(consulta())),
                child: const Text('Añadir con FutureBuilder'),
              ),
              for (final futuro in _futuros)
                FutureBuilder(
                  future: futuro,
                  builder: (context, snapshot) => Text(snapshot.data ?? '...'),
                ),
            ],
          ),
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => context.go('/pantalla1'),
        child: const Icon(Icons.arrow_forward),
      ),
    );
  }
}
