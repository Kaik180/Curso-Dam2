import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act09_cambiar_color/colores_screen.dart';

// UNIT 03 - Flutter resumido 3.5 (valores de retorno)
// ACTIVIDAD: Crea una pantalla para cambiar el color de la aplicación principal.
// Tiene varios botones, cada uno con un color, y al clicar vuelve a la
// pantalla principal con dicho color.
class PrincipalScreen extends StatefulWidget {
  const PrincipalScreen({super.key});

  @override
  State<PrincipalScreen> createState() => _PrincipalScreenState();
}

class _PrincipalScreenState extends State<PrincipalScreen> {
  Color? color;

  Future<void> _irColores(BuildContext context) async {
    final Color? respuesta = await Navigator.push(
      context,
      MaterialPageRoute(builder: (context) => const ColoresScreen()),
    );
    if (respuesta != null) setState(() => color = respuesta);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: color,
      appBar: AppBar(
        title: const Text('Pantalla principal'),
        backgroundColor: Colors.amber,
      ),
      body: Center(
        child: ElevatedButton(
          onPressed: () => _irColores(context),
          child: const Text("elegir color"),
        ),
      ),
    );
  }
}
