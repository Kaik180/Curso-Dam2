import 'package:flutter/material.dart';

// UNIT 03 - Flutter resumido 4.2
// ACTIVIDAD: En la tercera pantalla, crea un diálogo que pida un número y
// muestra si es par o no ("32 es un número par", "13 no es un número par").
class Screen3 extends StatefulWidget {
  const Screen3({super.key});

  @override
  State<Screen3> createState() => _Screen3State();
}

class _Screen3State extends State<Screen3> {
  String resultado = '';

  @override
  Widget build(BuildContext context) {
    return Column(
      mainAxisAlignment: MainAxisAlignment.center,
      children: [
        const Text("3"),
        Text(resultado),
        ElevatedButton(
          onPressed: () {
            Future<String?> response = showDialog<String?>(
              context: context,
              builder: (context) {
                TextEditingController controller = TextEditingController();
                return AlertDialog(
                  title: const Text("Introduce un número"),
                  content: TextField(
                    controller: controller,
                    keyboardType: TextInputType.number,
                  ),
                  actions: [
                    TextButton(
                      onPressed: () => Navigator.pop(context, controller.text),
                      child: const Text("Aceptar"),
                    ),
                  ],
                );
              },
            );
            response.then(
              (v) => setState(() {
                final int? numero = int.tryParse(v ?? '');
                if (numero == null) {
                  resultado = "No has introducido un número";
                } else if (numero % 2 == 0) {
                  resultado = "$numero es un número par";
                } else {
                  resultado = "$numero no es un número par";
                }
              }),
            );
          },
          child: const Text("Introducir número"),
        ),
      ],
    );
  }
}
