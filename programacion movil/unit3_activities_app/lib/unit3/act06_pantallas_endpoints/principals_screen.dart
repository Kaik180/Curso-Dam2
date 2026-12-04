import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/begudes_screen.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/entrants_screen.dart';
import 'package:unit3_activities_app/unit3/utils/endpoint_text.dart';

class PrincipalsScreen extends StatelessWidget {
  const PrincipalsScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Principals')),
      body: SingleChildScrollView(
        child: Column(
          children: [
            ElevatedButton(
              child: const Text('ir a Entrants'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const EntrantsScreen()),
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
            const EndpointText(uri: '/api/principals'),
          ],
        ),
      ),
    );
  }
}
