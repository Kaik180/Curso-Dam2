import 'dart:async';
import 'dart:convert';

import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:http/http.dart' as http;

const String urlBase = 'https://healthys-express-backend-production.up.railway.app';

// AsyncNotifier que guarda la información del endpoint consultado
class ApiAsyncNotifier extends AsyncNotifier<String> {
  @override
  FutureOr<String> build() {
    return 'Todavía no se ha consultado ningún endpoint';
  }

  // Se conecta al endpoint. Si es incorrecto el estado pasa a error.
  Future<void> conectar(String endpoint) async {
    state = const AsyncLoading();
    state = await AsyncValue.guard(() async {
      final response = await http.get(Uri.parse('$urlBase$endpoint'));
      if (response.statusCode != 200) {
        throw Exception('Endpoint incorrecto (código ${response.statusCode})');
      }
      return utf8.decode(response.bodyBytes);
    });
  }
}

final apiProviderAsync = AsyncNotifierProvider<ApiAsyncNotifier, String>(
  ApiAsyncNotifier.new,
);
