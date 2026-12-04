import 'package:flutter/material.dart';

// UNIT 03 - Flutter resumido 1.3
// ACTIVIDAD: Convierte la pantalla principal en StatefulWidget.
// Haz que cambie de color el fondo cuando cliques a un botón.
class Act04ColorFondo extends StatefulWidget {
  const Act04ColorFondo({super.key});

  @override
  State<Act04ColorFondo> createState() => _Act04ColorFondoState();
}

class _Act04ColorFondoState extends State<Act04ColorFondo> {
  bool azul = false;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: azul ? Colors.lightBlue : Colors.white,
      appBar: AppBar(
        title: const Text('App Bar'),
        backgroundColor: Colors.amber,
      ),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Counter(),
            ElevatedButton(
              onPressed: () => setState(() {
                azul = !azul;
              }),
              child: const Text('Cambiar color de fondo'),
            ),
          ],
        ),
      ),
    );
  }
}

class Counter extends StatefulWidget {
  const Counter({super.key});

  @override
  State<Counter> createState() => _CounterState();
}

class _CounterState extends State<Counter> {
  int counter = 0;
  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Text("Contador = $counter"),
        ElevatedButton(
          onPressed: () => setState(() {
            counter += 1;
          }),
          child: const Icon(Icons.add),
        ),
      ],
    );
  }
}
