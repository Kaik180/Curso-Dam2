import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;

// UNIT 03 - Flutter resumido 3.3 (refactorizar)
// Función y widget compartidos por las actividades del FutureBuilder,
// movidos a la carpeta utils para no repetir código.

const String urlBase = 'https://healthys-express-backend-production.up.railway.app';

// Consulta un endpoint de la API healthys y devuelve los nombres de los productos.
Future<String> getEndpoint(String uri) async {
  final response = await http.get(Uri.parse('$urlBase$uri'));
  if (response.statusCode != 200) {
    return 'Error ${response.statusCode}';
  }
  final List<dynamic> datos = jsonDecode(utf8.decode(response.bodyBytes));
  String texto = '';
  for (final producto in datos) {
    texto += '${producto['name']} - ${producto['price']} €\n';
  }
  return texto;
}

// Widget con FutureBuilder que muestra el resultado del endpoint en un Text.
class EndpointText extends StatelessWidget {
  final String uri;
  const EndpointText({required this.uri, super.key});

  @override
  Widget build(BuildContext context) {
    return FutureBuilder(
      future: getEndpoint(uri),
      initialData: "EN ESPERA",
      builder: (BuildContext context, AsyncSnapshot snapshot) {
        String text = "";
        if (snapshot.hasError) text = 'Error: ${snapshot.error}';
        if (snapshot.hasData) text = snapshot.data.toString();
        return Text(text);
      },
    );
  }
}
