%global debug_package %{nil}
%global _missing_build_ids_terminate_build 0

Name:           bird_exporter
Version:        1.7.2
Release:        1%{?dist}
Summary:        Prometheus exporter for BIRD routing daemon metrics

License:        MIT
URL:            https://github.com/czerwonk/bird_exporter

%ifarch aarch64
%global exporter_arch arm64
%global exporter_sha ceb46b30146481922cbc417217909c66a6cef20a45d15276919449e4e28a76fc
%else
%global exporter_arch amd64
%global exporter_sha 3b0420473e63ab0518193d3bebe351c11dc36081fd0c584b38d9f4e9ae9bfc1e
%endif

Source0: https://github.com/czerwonk/bird_exporter/releases/download/v%{version}/bird_exporter_%{version}_linux_%{exporter_arch}.tar.gz#/%{exporter_sha}
Source1: bird_exporter.service

BuildRequires:  systemd-rpm-macros

ExclusiveArch: x86_64 aarch64

%{?systemd_requires}
%{?sysusers_requires_compat}

%description
bird_exporter connects to BIRD control sockets and exposes routing metrics for
Prometheus scraping.

%prep
%setup -q -c -T
tar -xf %{SOURCE0}

%build
/bin/true

%install
install -D -m 0755 bird_exporter %{buildroot}%{_bindir}/bird_exporter
install -D -m 0644 LICENSE %{buildroot}%{_licensedir}/%{name}/LICENSE
NOTICE_DST="%{buildroot}%{_licensedir}/%{name}/NOTICE"
if [ -f NOTICE ]; then
  install -D -m 0644 NOTICE "$NOTICE_DST"
else
  install -D -m 0644 /dev/null "$NOTICE_DST"
  cat > "$NOTICE_DST" <<'EOF'
NOTICE file not provided in upstream release %{version}; placeholder added to document the absence for compliance.
EOF
fi

install -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/bird_exporter.service

install -d %{buildroot}%{_sysusersdir}
cat > %{buildroot}%{_sysusersdir}/bird_exporter.conf << 'EOF'
u bird_exporter - "Prometheus BIRD Exporter"
EOF

%post
%systemd_post bird_exporter.service

%preun
%systemd_preun bird_exporter.service

%postun
%systemd_postun_with_restart bird_exporter.service

%files
%{_bindir}/bird_exporter
%{_unitdir}/bird_exporter.service
%{_sysusersdir}/bird_exporter.conf
%license %{_licensedir}/%{name}/LICENSE
%license %{_licensedir}/%{name}/NOTICE

%changelog
* Thu Nov 26 2026 James Wilson <packages@thesystem.dev> - 1.7.2-1
- Rebase to upstream version 1.7.2

* Thu Oct 22 2026 James Wilson <packages@thesystem.dev> - 1.7.1-1
- Rebase to upstream version 1.7.1

* Wed Sep 30 2026 James Wilson <packages@thesystem.dev> - 1.7.0-1
- Rebase to upstream version 1.7.0

* Wed Aug 19 2026 James Wilson <packages@thesystem.dev> - 1.6.2-1
- Rebase to upstream version 1.6.2

* Sat Aug 15 2026 James Wilson <packages@thesystem.dev> - 1.6.1-1
- Rebase to upstream version 1.6.1

* Fri May 15 2026 James Wilson <packages@thesystem.dev> - 1.5.0-1
- Rebase to upstream version 1.5.0

* Thu Mar 26 2026 James Wilson <packages@thesystem.dev> - 1.4.5-1
- Initial RPM package
