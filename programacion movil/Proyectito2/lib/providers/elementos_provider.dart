import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:proyectito2/services/consulta.dart';

class ElementosNotifier extends AsyncNotifier<List<String>> {
  @override
  Future<List<String>> build() async => [];

  Future<void> anadir() async {
    final elemento = await consulta();
    state = AsyncData([...?state.value, elemento]);
  }
}

final elementosProvider =
    AsyncNotifierProvider<ElementosNotifier, List<String>>(
      ElementosNotifier.new,
    );
