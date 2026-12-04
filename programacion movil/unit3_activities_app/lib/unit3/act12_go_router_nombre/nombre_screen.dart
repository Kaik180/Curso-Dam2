import 'package:flutter/material.dart';

// UNIT 03 - Flutter resumido 5.1
// ACTIVIDAD: go_router para viajar a /Screen/:nombre. La pantalla muestra el
// valor del parámetro `nombre` en un Text centrado.
// (La ruta está definida en lib/routing/app_router.dart)
class NombreScreen extends StatelessWidget {
  final String nombre;
  const NombreScreen({required this.nombre, super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('/Screen/:nombre')),
      body: Center(child: Text(nombre)),
    );
  }
}
