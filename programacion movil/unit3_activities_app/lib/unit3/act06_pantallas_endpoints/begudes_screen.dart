import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/entrants_screen.dart';
import 'package:unit3_activities_app/unit3/act06_pantallas_endpoints/principals_screen.dart';
import 'package:unit3_activities_app/unit3/utils/endpoint_text.dart';

class BegudesScreen extends StatelessWidget {
  const BegudesScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Begudes')),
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
              child: const Text('ir a Principals'),
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => const PrincipalsScreen()),
                );
              },
            ),
            ElevatedButton(
              onPressed: () => Navigator.maybePop(context),
              child: const Text("volver"),
            ),
            const EndpointText(uri: '/api/begudes'),
          ],
        ),
      ),
    );
  }
}
