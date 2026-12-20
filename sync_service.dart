import 'dart:convert';
import 'package:http/http.dart' as http;
import 'local_store.dart';

class SyncService {
  // Replace with the deployed HTTPS API base URL.
  static const String baseUrl = 'https://YOUR-DOMAIN.example/api';
  static Future<void> pushPending(String accessToken) async {
    final database = await LocalStore.db;
    final rows = await database.query('sync_queue', orderBy: 'id ASC');
    if (rows.isEmpty) return;
    final operations = rows.map((r) => {
      'client_id': r['client_id'], 'type': r['type'], 'data': jsonDecode(r['payload'] as String)
    }).toList();
    final response = await http.post(Uri.parse('$baseUrl/sync/push/'),
      headers: {'Authorization': 'Bearer $accessToken', 'Content-Type': 'application/json'},
      body: jsonEncode({'operations': operations}));
    if (response.statusCode == 200) {
      final result = jsonDecode(response.body)['results'] as List;
      for (final item in result) {
        if (item['status'] == 'accepted' || item['status'] == 'duplicate') {
          await database.delete('sync_queue', where: 'client_id = ?', whereArgs: [item['client_id']]);
        } else {
          await database.rawUpdate('UPDATE sync_queue SET attempts = attempts + 1 WHERE client_id = ?', [item['client_id']]);
        }
      }
    } else {
      throw Exception('Sync failed: HTTP ${response.statusCode}');
    }
  }
}
