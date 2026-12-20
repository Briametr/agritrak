import 'dart:convert';
import 'package:http/http.dart' as http;

class AgriTrackAiService {
  static const String baseUrl = 'https://YOUR-DOMAIN.example/api';

  static Future<Map<String, dynamic>> getReport({
    required String token, String? start, String? end,
  }) async {
    final query = <String, String>{};
    if (start != null) query['start'] = start;
    if (end != null) query['end'] = end;
    final uri = Uri.parse('$baseUrl/reports/summary/').replace(queryParameters: query);
    final response = await http.get(uri, headers: {'Authorization': 'Bearer $token'});
    if (response.statusCode != 200) throw Exception('Report request failed: HTTP ${response.statusCode}');
    return jsonDecode(response.body) as Map<String, dynamic>;
  }

  static Future<Map<String, dynamic>> getPlanningAdvice({required String token}) async {
    final response = await http.get(Uri.parse('$baseUrl/planning/advice/'),
      headers: {'Authorization': 'Bearer $token'});
    if (response.statusCode != 200) throw Exception('Planning advice failed: HTTP ${response.statusCode}');
    return jsonDecode(response.body) as Map<String, dynamic>;
  }
}
