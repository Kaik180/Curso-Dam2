import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:proyectito2/providers/nombre_provider.dart';

class Pantalla2 extends ConsumerStatefulWidget {
  const Pantalla2({super.key});

  @override
  ConsumerState<Pantalla2> createState() => _Pantalla2State();
}

class _Pantalla2State extends ConsumerState<Pantalla2> {
  late final _controller = TextEditingController(
    text: ref.read(nombreProvider),
  );

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Text('2'),
            TextField(
              controller: _controller,
              onChanged: ref.read(nombreProvider.notifier).cambiar,
            ),
          ],
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => context.go('/pantalla3'),
        child: const Icon(Icons.arrow_forward),
      ),
    );
  }
}
