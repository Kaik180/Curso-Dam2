import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:proyectito2/providers/nombre_provider.dart';
import 'package:proyectito2/widgets/botones_navegacion.dart';

// El nombre se guarda en un provider y el controlador en un estado normal
class Pantalla2 extends ConsumerStatefulWidget {
  const Pantalla2({super.key});

  @override
  ConsumerState<Pantalla2> createState() => _Pantalla2State();
}

class _Pantalla2State extends ConsumerState<Pantalla2> {
  final TextEditingController _controller = TextEditingController();

  @override
  void initState() {
    super.initState();
    _controller.text = ref.read(nombreProvider);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 2')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const Text('2', style: TextStyle(fontSize: 96)),
              TextField(
                controller: _controller,
                decoration: const InputDecoration(labelText: 'Nombre'),
                onChanged: (texto) =>
                    ref.read(nombreProvider.notifier).cambiar(texto),
              ),
            ],
          ),
        ),
      ),
      bottomNavigationBar: const BotonesNavegacion(),
    );
  }
}
