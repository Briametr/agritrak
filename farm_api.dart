import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

/// API helpers. Pass the signed-in user's JWT access token.
/// Change baseUrl to the deployed HTTPS backend address.
class FarmApi {
  static const String baseUrl = 'https://YOUR-DOMAIN.example/api';

  static Map<String, String> _headers(String token) => {
    'Authorization': 'Bearer $token',
    'Accept': 'application/json',
  };

  /// Upload a photograph and associate it with a particular farm section.
  static Future<void> uploadFarmPhoto({
    required String token,
    required int sectionId,
    required File image,
    String caption = '',
  }) async {
    final request = http.MultipartRequest('POST', Uri.parse('$baseUrl/photos/'));
    request.headers.addAll(_headers(token));
    request.fields['section'] = sectionId.toString();
    request.fields['caption'] = caption;
    request.files.add(await http.MultipartFile.fromPath('image', image.path));
    final streamed = await request.send();
    if (streamed.statusCode < 200 || streamed.statusCode >= 300) {
      throw Exception('Photo upload failed: HTTP ${streamed.statusCode}');
    }
  }

  /// Create a commodity or rename an existing commodity.
  static Future<void> saveCommodity({
    required String token,
    required String name,
    int? id,
    bool active = true,
  }) async {
    final uri = Uri.parse('$baseUrl/commodities/${id == null ? '' : '$id/'}');
    final request = id == null
        ? http.Request('POST', uri)
        : http.Request('PATCH', uri);
    request.headers.addAll(_headers(token));
    request.headers['Content-Type'] = 'application/json';
    request.body = jsonEncode({'name': name, 'active': active});
    final response = await http.Client().send(request);
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw Exception('Commodity save failed: HTTP ${response.statusCode}');
    }
  }


  /// Send a bulk SMS or WhatsApp notification. The backend enforces admin role
  /// and sends only to workers who have opted in to that channel.
  static Future<Map<String, dynamic>> sendBulkNotification({
    required String token,
    required String channel, // SMS or WHATSAPP
    required String message,
    List<int> workerIds = const [],
    List<int> sectionIds = const [],
  }) async {
    final response = await http.post(
      Uri.parse('$baseUrl/notifications/'),
      headers: {..._headers(token), 'Content-Type': 'application/json'},
      body: jsonEncode({
        'channel': channel,
        'message': message,
        'worker_ids': workerIds,
        'section_ids': sectionIds,
      }),
    );
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw Exception('Notification failed: HTTP ${response.statusCode} ${response.body}');
    }
    return jsonDecode(response.body) as Map<String, dynamic>;
  }
}
