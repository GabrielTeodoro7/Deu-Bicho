// The captions of the opening, out of an SRT file.
#include "Rules/Subtitles.h"
#include <cassert>
int main() {
  const auto s=deubicho::ReadSrt("\xEF\xBB\xBF" "1\r\n00:00:01,500 --> 00:00:03,000\r\nNããão!\r\n\r\n2\r\n00:01:02.250 --> 01:00:00.000\r\nCalma,\r\ncalma.\r\n\r\n3\r\nisto --> quebrado\r\nfora\r\n\r\n4\n00:02:00,000 --> 00:02:01,000\nFim");
  assert(s.size()==3);
  assert(s[0].from==1.5f && s[0].until==3 && s[0].text=="Nããão!");
  assert(s[1].from==62.25f && s[1].until==3600 && s[1].text=="Calma,\ncalma.");
  assert(s[2].text=="Fim");
  assert(deubicho::ReadSrt("").empty());
  std::puts("subtitles ok");
}
