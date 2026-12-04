import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/begudes_screen.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/principals_screen.dart';
import 'package:unit3_activities_app/unit3/utils/endpoint_text.dart';

// UNIT 03 - Flutter resumido 3.1
// ACTIVIDAD: Una pantalla por cada endpoint. Navega entre ellas con push y
// vuelve a la anterior con pop.
class EntrantsScreen extends StatelessWidget {
  const EntrantsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Entrants')),
      body: SingleChildScrollView(
        child: Column(
          children: [
            ElevatedButton(
              child: const Text('ir a Principals'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const PrincipalsScreen()),
                );
              },
            ),
            ElevatedButton(
              child: const Text('ir a Begudes'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const BegudesScreen()),
                );
              },
            ),
            ElevatedButton(
              onPressed: () => Navigator.maybePop(context),
              child: const Text("volver"),
            ),
            const EndpointText(uri: '/api/entrants'),
          ],
        ),
      ),
    );
  }
}
