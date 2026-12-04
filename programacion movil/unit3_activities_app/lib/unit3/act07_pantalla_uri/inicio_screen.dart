import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act07_pantalla_uri/endpoint_screen.dart';

// UNIT 03 - Flutter resumido 3.2
// ACTIVIDAD: Una sola pantalla que recibe como argumento el URI.
// En la pantalla inicial hay tantos botones como endpoints.
class InicioScreen extends StatelessWidget {
  const InicioScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Elige un endpoint')),
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            ElevatedButton(
              child: const Text('/api/entrants'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => const EndpointScreen(uri: '/api/entrants'),
                  ),
                );
              },
            ),
            ElevatedButton(
              child: const Text('/api/principals'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => const EndpointScreen(uri: '/api/principals'),
                  ),
                );
              },
            ),
            ElevatedButton(
              child: const Text('/api/begudes'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => const EndpointScreen(uri: '/api/begudes'),
                  ),
                );
              },
            ),
          ],
        ),
      ),
    );
  }
}
