/* SwitchRecomp - Copyright 2026 MZ Labs
   Licensed under the GNU Affero General Public License v3.0, see LICENSE.txt and NOTICE.txt.
   Forks and derived works have to keep the credit to SwitchRecomp by MZ Labs and the startup screen. */
/* Issue #80: a shader cache path with characters outside ASCII (an accented folder, or one the ANSI code page can't spell at all) is the folder
   nxs_rt.c creates and reads, with no stray folder beside it. Links the NVN layer's real objects; after python tools/build_nvn.py:
   x86_64-w64-mingw32-gcc tests/test_nxs_cache_path.c build/nvn/gfx_nxs_rt_c.o build/nvn/host_nvn_host_c.o -o build/test_nxs_cache_path.exe
   Run it from the repo: it works in tmp\ and deletes what it made. It starts itself again with the path in the environment, as the launcher does. */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <windows.h>

const char *plat_getenv_u8(const char *name, char *buf, size_t n);
int nxs_rt_enabled(void);
const char *nxs_rt_cache_dir(void);

/* what nxs_rt.c and nvn_host.c need from the rest of the runtime and the NVN layer */
void swr_nvn_log(const char *s) { fputs(s, stdout); }
void prog_key(void) { abort(); }
void *nxrt_hle_table; unsigned nxrt_hle_count;
long plat_lazy_try(void *e) { (void)e; return 0; }
void swr_nvn_fatal(const char *s) { fputs(s, stderr); abort(); }
const char *swr_nvn_log_dir(void) { return "."; }
void swr_nvn_cur_cpu(void) { abort(); } void swr_nvn_frame(void) { abort(); } void swr_nvn_guest_call(void) { abort(); } void swr_nvn_guest_ns(void) { abort(); }
void swr_nvn_slot_addr(void) { abort(); } void swr_nvn_symbol(void) { abort(); } void swr_nvn_vi_crop(void) { abort(); }

static int count_entries(const wchar_t *dir) {
    wchar_t q[MAX_PATH]; _snwprintf(q, MAX_PATH, L"%ls\\*", dir); q[MAX_PATH - 1] = 0;
    WIN32_FIND_DATAW f; HANDLE h = FindFirstFileW(q, &f); int n = 0;
    if (h == INVALID_HANDLE_VALUE) return -1;
    do if (wcscmp(f.cFileName, L".") && wcscmp(f.cFileName, L"..")) n++; while (FindNextFileW(h, &f));
    FindClose(h); return n;
}
static void rmtree(const wchar_t *dir) {
    wchar_t q[MAX_PATH]; _snwprintf(q, MAX_PATH, L"%ls\\*", dir); q[MAX_PATH - 1] = 0;
    WIN32_FIND_DATAW f; HANDLE h = FindFirstFileW(q, &f);
    if (h != INVALID_HANDLE_VALUE) {
        do if (wcscmp(f.cFileName, L".") && wcscmp(f.cFileName, L"..")) {
            wchar_t p[MAX_PATH]; _snwprintf(p, MAX_PATH, L"%ls\\%ls", dir, f.cFileName); p[MAX_PATH - 1] = 0;
            if (f.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) rmtree(p); else DeleteFileW(p);
        } while (FindNextFileW(h, &f));
        FindClose(h);
    }
    RemoveDirectoryW(dir);
}

static void paths(wchar_t *root, wchar_t *area, wchar_t *cache) {   // tmp\Área\<U+200E>name\cache: U+200E is in no ANSI code page (the operator's folders have it)
    GetFullPathNameW(L"tmp", MAX_PATH, root, NULL);
    _snwprintf(area, MAX_PATH, L"%ls\\\u00c1rea", root); area[MAX_PATH - 1] = 0;
    _snwprintf(cache, MAX_PATH, L"%ls\\\u200ename\\cache", area); cache[MAX_PATH - 1] = 0;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IONBF, 0);
    wchar_t root[MAX_PATH], area[MAX_PATH], cache[MAX_PATH]; paths(root, area, cache);
    if (argc < 2) {   // the launcher's side: the paths go in a new process's environment (launcher/core.py), where the C runtime's getenv reads them in ANSI
        CreateDirectoryW(root, NULL);
        assert(GetFileAttributesW(area) == INVALID_FILE_ATTRIBUTES);   // nothing left from an earlier run
        SetEnvironmentVariableW(L"NXRT_SHADER_CACHE", cache); SetEnvironmentVariableW(L"NXRT_SHADER_TOOL", L"off");
        wchar_t self[MAX_PATH], cmd[MAX_PATH + 16]; GetModuleFileNameW(NULL, self, MAX_PATH); _snwprintf(cmd, MAX_PATH + 16, L"\"%ls\" game", self); cmd[MAX_PATH + 15] = 0;
        STARTUPINFOW si = {sizeof si}; PROCESS_INFORMATION pi; DWORD code = 1;
        if (!CreateProcessW(NULL, cmd, NULL, NULL, TRUE, 0, NULL, NULL, &si, &pi)) return 1;
        WaitForSingleObject(pi.hProcess, INFINITE); GetExitCodeProcess(pi.hProcess, &code); CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
        rmtree(area);
        if (!count_entries(root)) RemoveDirectoryW(root);
        printf(code ? "FAILED\n" : "ok\n");
        return (int)code;
    }
    (void)argv;
    char buf[1024], want[1024];
    // an unset or empty variable reads as NULL with buf empty, as the call sites test e && *e
    SetEnvironmentVariableW(L"NXRT_TEST_U8", NULL); strcpy(buf, "x");
    assert(!plat_getenv_u8("NXRT_TEST_U8", buf, sizeof buf) && !*buf);
    // a value too long for buf is refused whole, never cut
    SetEnvironmentVariableW(L"NXRT_TEST_U8", L"\u00c1rea de Trabalho");
    assert(!plat_getenv_u8("NXRT_TEST_U8", buf, 8) && !*buf);
    assert(plat_getenv_u8("NXRT_TEST_U8", buf, sizeof buf) && !strcmp(buf, "\xc3\x81rea de Trabalho"));
    // nvn_hook.c sets its defaults with _putenv in the ANSI code page: they read back the same in UTF-8
    { char ansi[64]; BOOL lost = FALSE;
      if (WideCharToMultiByte(CP_ACP, 0, L"NXRT_TEST_U8=\u00c1rea", -1, ansi, sizeof ansi, NULL, &lost) && !lost) {
          assert(!_putenv(ansi));
          assert(plat_getenv_u8("NXRT_TEST_U8", buf, sizeof buf) && !strcmp(buf, "\xc3\x81rea"));
      } else printf("note: the ANSI code page can't spell the test name, the _putenv check is skipped\n"); }

    int before = count_entries(root);
    _putenv("SWR_NXS_LIVE=1");   // as nvn_hook.c does once the live translator started: nxs_rt.c creates the folder
    WideCharToMultiByte(CP_UTF8, 0, cache, -1, want, sizeof want, NULL, NULL);
    int on = nxs_rt_enabled();
    const char *got = nxs_rt_cache_dir();
    printf("cache dir (UTF-8): %s\n", got);
    DWORD a = GetFileAttributesW(cache);
    assert(!strcmp(got, want));   // the path the launcher passed, byte for byte
    assert(on);                   // the cache is on: the folder was made and found
    assert(a != INVALID_FILE_ATTRIBUTES && (a & FILE_ATTRIBUTE_DIRECTORY));   // made at the right place
    assert(count_entries(root) == before + 1);   // and nowhere else (before the fix: tmp\<U+FFFD>rea or tmp\?rea)
    return 0;
}
