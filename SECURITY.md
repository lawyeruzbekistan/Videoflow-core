# Security

Do not include credentials, private text or personal information in reports.
For a vulnerability, use GitHub's private vulnerability reporting if enabled;
otherwise open a minimal issue requesting a private contact channel, without
publishing exploit details. Include the affected version and reproducible
conditions privately. Report problems in the upstream TTS dependency to its
maintainers where appropriate.

The program intentionally avoids silent network requests. Online TTS sends
narration text to an external service; local video assembly does not use it.
