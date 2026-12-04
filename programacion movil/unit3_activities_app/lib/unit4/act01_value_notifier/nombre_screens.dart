import 'package:flutter/material.dart';

// UNIT 04 - Flutter avanzado resumido 2 (ValueNotifier)
// ACTIVIDAD: App con 2 pantallas. En todas se ve un nombre, pero solo se edita
// en la segunda pantalla, con un TextField. Usa ValueNotifier.

final nombre = ValueNotifier<String>('sin nombre');

class NombreScreen1 extends StatelessWidget {
  const NombreScreen1({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 1')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            ValueListenableBuilder<String>(
              valueListenable: nombre,
              builder: (context, value, child) {
                return Text("Nombre: $value");
              },
            ),
            ElevatedButton(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const NombreScreen2()),
                );
              },
              child: const Text('Ir a la pantalla 2'),
            ),
          ],
        ),
      ),
    );
  }
}

class NombreScreen2 extends StatelessWidget {
  const NombreScreen2({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 2')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            ValueListenableBuilder<String>(
              valueListenable: nombre,
              builder: (context, value, child) {
                return Text("Nombre: $value");
              },
            ),
            // El TextField cambia el valor del notifier al escribir
            TextField(
              decoration: const InputDecoration(labelText: 'Escribe el nombre'),
              onChanged: (texto) => nombre.value = texto,
            ),
          ],
        ),
      ),
    );
  }
}
