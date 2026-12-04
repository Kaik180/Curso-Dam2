import 'package:flutter/material.dart';
import 'package:unit3_activities_app/unit3/utils/endpoint_text.dart';

// UNIT 03 - Flutter resumido 2
// ACTIVIDAD: Crea otro FutureBuilder que consulte la API healthys y muestre
// los resultados de un endpoint (por ejemplo /api/entrants) en un Text.

Future<String> asyncFunction() {
  return Future.delayed(const Duration(seconds: 5), () {
    return 'valor de retorno';
  });
}

class MyWidgetAsync extends StatelessWidget {
  const MyWidgetAsync({super.key});

  @override
  Widget build(BuildContext context) {
    return FutureBuilder(
      future: asyncFunction(),
      initialData: "EN ESPERA",
      builder: (BuildContext context, AsyncSnapshot snapshot) {
        String text = "";
        if (snapshot.hasData) text = snapshot.data.toString();
        return Text(text);
      },
    );
  }
}

class Act05FutureBuilder extends StatelessWidget {
  const Act05FutureBuilder({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('FutureBuilder')),
      body: const SingleChildScrollView(
        child: Column(
          children: [
            // FutureBuilder del ejemplo
            MyWidgetAsync(),
            Divider(),
            // El otro FutureBuilder: consulta /api/entrants
            Text('/api/entrants:'),
            EndpointText(uri: '/api/entrants'),
          ],
        ),
      ),
    );
  }
}
