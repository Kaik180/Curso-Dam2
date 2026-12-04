import 'package:flutter/material.dart';

// UNIT 03 - Flutter resumido 1.1
// ACTIVIDAD: Crea tu propio programa. Mete el texto directamente en el body
// del Scaffold y prueba otros widgets de posicionamiento como Align.
class Act02Align extends StatelessWidget {
  const Act02Align({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Hello World y Align')),
      body: const Column(
        children: [
          // Texto directamente en el body
          Text('Hello World!'),
          Expanded(
            child: Align(
              alignment: Alignment(-1.0, -1.0), // arriba a la izquierda
              child: Text('Arriba izquierda'),
            ),
          ),
          Expanded(
            child: Align(
              alignment: Alignment(0.0, 0.0), // centro
              child: Text('Centro'),
            ),
          ),
          Expanded(
            child: Align(
              alignment: Alignment(1.0, 1.0), // abajo a la derecha
              child: Text('Abajo derecha'),
            ),
          ),
        ],
      ),
    );
  }
}
