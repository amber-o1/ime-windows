// rime_dump: offline candidate dumper for M2 dataset building.
// Links librime 1.19.1 (rime.dll) and reads the deployed rime-ice config.
// Usage: rime_dump.exe <rime_dir> <cases.tsv> <out.jsonl> [--no-emoji] [--pages N]
//   cases.tsv: one case per line: id<TAB>pinyin_input   (lines starting with # ignored)
//   rime_dir : directory holding the deployed rime-ice data (yaml + build/)
//   out.jsonl: one JSON object per line: {id,input,preedit,commit_preview,candidates:[{text,comment}]}

#include <rime_api.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

static std::string json_escape(const char* s) {
  if (!s) return "";
  std::string out;
  for (const unsigned char* p = (const unsigned char*)s; *p; ++p) {
    switch (*p) {
      case '"': out += "\\\""; break;
      case '\\': out += "\\\\"; break;
      case '\b': out += "\\b"; break;
      case '\f': out += "\\f"; break;
      case '\n': out += "\\n"; break;
      case '\r': out += "\\r"; break;
      case '\t': out += "\\t"; break;
      default:
        if (*p < 0x20) {
          char buf[8];
          snprintf(buf, sizeof(buf), "\\u%04x", *p);
          out += buf;
        } else {
          out += (char)*p;
        }
    }
  }
  return out;
}

int main(int argc, char** argv) {
  if (argc < 4) {
    fprintf(stderr, "usage: %s <rime_dir> <cases.tsv> <out.jsonl> [--no-emoji] [--pages N]\n", argv[0]);
    return 2;
  }
  const char* rime_dir = argv[1];
  const char* cases_path = argv[2];
  const char* out_path = argv[3];
  bool no_emoji = false;
  int pages = 1;
  for (int i = 4; i < argc; ++i) {
    if (!strcmp(argv[i], "--no-emoji")) no_emoji = true;
    else if (!strcmp(argv[i], "--pages") && i + 1 < argc) pages = atoi(argv[++i]);
  }

  std::ifstream fin(cases_path, std::ios::binary);
  if (!fin) { fprintf(stderr, "cannot open cases: %s\n", cases_path); return 2; }
  std::vector<std::pair<std::string, std::string>> cases;
  {
    std::string line;
    while (std::getline(fin, line)) {
      if (!line.empty() && line.back() == '\r') line.pop_back();
      if (line.empty() || line[0] == '#') continue;
      size_t t = line.find('\t');
      if (t == std::string::npos) continue;
      cases.emplace_back(line.substr(0, t), line.substr(t + 1));
    }
  }
  fprintf(stderr, "cases=%zu rime_dir=%s no_emoji=%d pages=%d\n", cases.size(), rime_dir, (int)no_emoji, pages);

  RimeApi* api = rime_get_api();
  if (!api) { fprintf(stderr, "rime_get_api failed\n"); return 3; }
  RIME_STRUCT(RimeTraits, traits);
  traits.shared_data_dir = rime_dir;
  traits.user_data_dir = rime_dir;
  traits.prebuilt_data_dir = rime_dir;
  traits.distribution_name = "ime-windows-m2";
  traits.distribution_code_name = "ime-m2-rime-dump";
  traits.distribution_version = "0.1";
  traits.app_name = "rime.ime_m2_dump";
  traits.log_dir = "";
  traits.min_log_level = 2;
  api->setup(&traits);
  api->initialize(NULL);
  if (api->start_maintenance(False)) {
    api->join_maintenance_thread();
  }

  RimeSessionId sid = api->create_session();
  if (!sid) { fprintf(stderr, "create_session failed\n"); return 4; }
  if (!api->select_schema(sid, "rime_ice")) {
    fprintf(stderr, "select_schema rime_ice failed\n");
    return 5;
  }
  api->set_option(sid, "ascii_mode", False);
  api->set_option(sid, "emoji", no_emoji ? False : True);

  FILE* fout = fopen(out_path, "wb");
  if (!fout) { fprintf(stderr, "cannot open out: %s\n", out_path); return 6; }

  const int kReleaseMask = 1 << 30;
  for (auto& c : cases) {
    api->clear_composition(sid);
    const std::string& input = c.second;
    for (unsigned char ch : input) {
      if (ch == ' ' || ch == '\t') continue;
      api->process_key(sid, (int)ch, 0);
      api->process_key(sid, (int)ch, kReleaseMask);
    }
    std::string preedit, preview, committed;
    {
      RIME_STRUCT(RimeCommit, commit);
      if (api->get_commit(sid, &commit)) {
        if (commit.text) committed = commit.text;
        api->free_commit(&commit);
      }
    }
    std::vector<std::pair<std::string, std::string>> cands;
    for (int p = 0; p < pages; ++p) {
      RIME_STRUCT(RimeContext, ctx);
      if (!api->get_context(sid, &ctx)) break;
      bool last_page = (ctx.menu.is_last_page != False);
      int n_cand = ctx.menu.num_candidates;
      if (p == 0) {
        if (ctx.composition.preedit) preedit = ctx.composition.preedit;
        if (ctx.commit_text_preview) preview = ctx.commit_text_preview;
      }
      for (int i = 0; i < ctx.menu.num_candidates; ++i) {
        const RimeCandidate& cd = ctx.menu.candidates[i];
        cands.emplace_back(cd.text ? cd.text : "", cd.comment ? cd.comment : "");
      }
      api->free_context(&ctx);
      if (n_cand == 0 || last_page || !committed.empty()) break;
      if (p + 1 < pages) {
        // page down key in rime-ice navigator: '='
        if (!api->process_key(sid, '=', 0)) break;
        api->process_key(sid, '=', kReleaseMask);
      }
    }
    fprintf(fout, "{\"id\":\"%s\",\"input\":\"%s\",\"preedit\":\"%s\",\"commit_preview\":\"%s\",\"commit_text\":\"%s\",\"candidates\":[",
            json_escape(c.first.c_str()).c_str(), json_escape(input.c_str()).c_str(),
            json_escape(preedit.c_str()).c_str(), json_escape(preview.c_str()).c_str(),
            json_escape(committed.c_str()).c_str());
    for (size_t i = 0; i < cands.size(); ++i) {
      fprintf(fout, "%s{\"text\":\"%s\",\"comment\":\"%s\"}", i ? "," : "",
              json_escape(cands[i].first.c_str()).c_str(), json_escape(cands[i].second.c_str()).c_str());
    }
    fprintf(fout, "]}\n");
  }
  fclose(fout);
  api->destroy_session(sid);
  api->finalize();
  fprintf(stderr, "done\n");
  return 0;
}
