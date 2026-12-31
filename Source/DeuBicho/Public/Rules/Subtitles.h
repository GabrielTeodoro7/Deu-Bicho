#pragma once
// DEU BICHO! — Gabriel Teodoro / GATEON Games
// The captions of the opening: an SRT file in UTF-8, with any kind of line end. Entries it cannot read are left out.
#include <cstdio>
#include <string>
#include <vector>
namespace deubicho {
struct FSub { float from,until; std::string text; };
inline std::vector<FSub> ReadSrt(const std::string& file) {
  std::vector<FSub> all;
  bool open=false; // inside an entry, until an empty line
  for (std::size_t at=file.rfind("\xEF\xBB\xBF",0)==0 ? 3 : 0;at<file.size();) {
    std::size_t end=file.find('\n',at);
    if (end==std::string::npos) end=file.size();
    std::string line=file.substr(at,end-at);
    at=end+1;
    while (!line.empty() && (line.back()=='\r' || line.back()==' ')) line.pop_back();
    int t[8];
    if (line.find("-->")!=std::string::npos) {
      open=std::sscanf(line.c_str(),"%d:%d:%d%*[,.]%d --> %d:%d:%d%*[,.]%d",t,t+1,t+2,t+3,t+4,t+5,t+6,t+7)==8;
      if (open) all.push_back({t[0]*3600+t[1]*60+t[2]+t[3]*.001f,t[4]*3600+t[5]*60+t[6]+t[7]*.001f,{}});
    }
    else if (line.empty()) open=false;
    else if (open) all.back().text+=(all.back().text.empty() ? "" : "\n")+line;
  }
  return all;
}
}
