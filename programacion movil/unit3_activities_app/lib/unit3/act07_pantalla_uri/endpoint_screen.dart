import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/utils/endpoint_text.dart';

// Pantalla única que recibe el URI como argumento en el constructor.
class EndpointScreen extends StatelessWidget {
  final String uri;
  const EndpointScreen({required this.uri, super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(uri)),
      body: SingleChildScrollView(
        child: Column(
          children: [
            ElevatedButton(
              onPressed: () => Navigator.maybePop(context),
              child: const Text("volver"),
            ),
            EndpointText(uri: uri),
          ],
        ),
      ),
    );
  }
}
