import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

// Botones para ir de una pantalla a otra
class BotonesNavegacion extends StatelessWidget {
  const BotonesNavegacion({super.key});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.all(16),
        // Wrap: en pantallas estrechas los botones pasan a otra línea
        child: Wrap(
          alignment: WrapAlignment.spaceEvenly,
          spacing: 8,
          runSpacing: 8,
          children: [
            for (final numero in [1, 2, 3])
              ElevatedButton(
                onPressed: () => context.go('/pantalla$numero'),
                child: Text('Pantalla $numero'),
              ),
          ],
        ),
      ),
    );
  }
}
