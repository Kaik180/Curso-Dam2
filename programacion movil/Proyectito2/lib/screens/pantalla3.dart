import 'package:flutter/material.dart';
import 'package:proyectito2/widgets/botones_navegacion.dart';
import 'package:proyectito2/widgets/lista_future_builder.dart';
import 'package:proyectito2/widgets/lista_provider.dart';

// La misma lista de dos formas, una al lado de la otra para compararlas
class Pantalla3 extends StatelessWidget {
  const Pantalla3({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Pantalla 3')),
      body: const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text('3', style: TextStyle(fontSize: 96)),
            Flexible(
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(child: ListaProvider()),
                  Expanded(child: ListaFutureBuilder()),
                ],
              ),
            ),
          ],
        ),
      ),
      bottomNavigationBar: const BotonesNavegacion(),
    );
  }
}
