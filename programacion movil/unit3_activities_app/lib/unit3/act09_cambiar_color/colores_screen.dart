import 'package:flutter/material.dart';

// Pantalla con un botón por color. El pop devuelve el color elegido.
class ColoresScreen extends StatelessWidget {
  const ColoresScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Elige un color')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            ElevatedButton(
              onPressed: () => Navigator.pop(context, Colors.red),
              child: const Text("Rojo"),
            ),
            ElevatedButton(
              onPressed: () => Navigator.pop(context, Colors.green),
              child: const Text("Verde"),
            ),
            ElevatedButton(
              onPressed: () => Navigator.pop(context, Colors.blue),
              child: const Text("Azul"),
            ),
          ],
        ),
      ),
    );
  }
}
