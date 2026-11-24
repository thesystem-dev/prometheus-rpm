%global debug_package %{nil}
%global _missing_build_ids_terminate_build 0

Name:           redis_exporter
Version:        1.99.0
Release:        1%{?dist}
Summary:        Prometheus exporter for Redis metrics

License:        MIT
URL:            https://github.com/oliver006/redis_exporter

%ifarch aarch64
%global exporter_arch arm64
%global exporter_sha 3b6959d384781caa83e2d434d867d4b9251ae0bdccb13098aadb7b3ce26669fe
%else
%global exporter_arch amd64
%global exporter_sha 93c7949cb06ea7075cb3b67a8c60937848063d0c9f2ab0521857e44720735ac7
%endif

Source0: https://github.com/oliver006/redis_exporter/releases/download/v%{version}/redis_exporter-v%{version}.linux-%{exporter_arch}.tar.gz#/%{exporter_sha}
Source1: redis_exporter.service

BuildRequires:  systemd-rpm-macros

ExclusiveArch: x86_64 aarch64

%{?systemd_requires}
%{?sysusers_requires_compat}

%description
The redis_exporter bridges Redis metrics (command stats, replication,
memory, keyspace) into Prometheus format.

%prep
%setup -q -c -T
tar -xf %{SOURCE0}

%build
/bin/true

%install
cd redis_exporter-v%{version}.linux-%{exporter_arch}
install -D -m 0755 redis_exporter %{buildroot}%{_bindir}/redis_exporter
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


cd ..
install -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/redis_exporter.service

install -d %{buildroot}%{_sysusersdir}
cat > %{buildroot}%{_sysusersdir}/redis_exporter.conf << 'EOF'
u redis_exporter - "Prometheus Redis Exporter"
EOF

%post
%systemd_post redis_exporter.service

%preun
%systemd_preun redis_exporter.service

%postun
%systemd_postun_with_restart redis_exporter.service

%files
%{_bindir}/redis_exporter
%{_unitdir}/redis_exporter.service
%{_sysusersdir}/redis_exporter.conf
%license %{_licensedir}/%{name}/LICENSE
%license %{_licensedir}/%{name}/NOTICE

%changelog
* Tue Nov 24 2026 James Wilson <packages@thesystem.dev> - 1.99.0-1
- Rebase to upstream version 1.99.0

* Sat Nov 21 2026 James Wilson <packages@thesystem.dev> - 1.98.0-1
- Rebase to upstream version 1.98.0

* Wed Nov 04 2026 James Wilson <packages@thesystem.dev> - 1.97.0-1
- Rebase to upstream version 1.97.0

* Sat Oct 24 2026 James Wilson <packages@thesystem.dev> - 1.96.0-1
- Rebase to upstream version 1.96.0

* Thu Oct 22 2026 James Wilson <packages@thesystem.dev> - 1.95.0-1
- Rebase to upstream version 1.95.0

* Thu Oct 15 2026 James Wilson <packages@thesystem.dev> - 1.94.0-1
- Rebase to upstream version 1.94.0

* Thu Oct 01 2026 James Wilson <packages@thesystem.dev> - 1.93.0-1
- Rebase to upstream version 1.93.0

* Wed Sep 30 2026 James Wilson <packages@thesystem.dev> - 1.92.1-1
- Rebase to upstream version 1.92.1

* Wed Sep 23 2026 James Wilson <packages@thesystem.dev> - 1.92.0-1
- Rebase to upstream version 1.92.0

* Tue Sep 08 2026 James Wilson <packages@thesystem.dev> - 1.91.1-1
- Rebase to upstream version 1.91.1

* Mon Sep 07 2026 James Wilson <packages@thesystem.dev> - 1.91.0-1
- Rebase to upstream version 1.91.0

* Thu Aug 27 2026 James Wilson <packages@thesystem.dev> - 1.90.0-1
- Rebase to upstream version 1.90.0

* Sun Aug 09 2026 James Wilson <packages@thesystem.dev> - 1.89.0-1
- Rebase to upstream version 1.89.0

* Wed Jul 29 2026 James Wilson <packages@thesystem.dev> - 1.88.0-1
- Rebase to upstream version 1.88.0

* Thu Jul 16 2026 James Wilson <packages@thesystem.dev> - 1.87.0-1
- Rebase to upstream version 1.87.0

* Thu Jun 11 2026 James Wilson <packages@thesystem.dev> - 1.86.0-1
- Rebase to upstream version 1.86.0

* Fri Jun 05 2026 James Wilson <packages@thesystem.dev> - 1.85.0-1
- Rebase to upstream version 1.85.0

* Mon May 25 2026 James Wilson <packages@thesystem.dev> - 1.84.0-1
- Rebase to upstream version 1.84.0

* Sun May 10 2026 James Wilson <packages@thesystem.dev> - 1.83.0-1
- Rebase to upstream version 1.83.0

* Tue Mar 10 2026 James Wilson <packages@thesystem.dev> - 1.82.0-1
- Rebase to upstream version 1.82.0

* Mon Feb 16 2026 James Wilson <packages@thesystem.dev> - 1.81.0-1
- Rebase to upstream version 1.81.0

* Tue Jan 27 2026 James Wilson <packages@thesystem.dev> - 1.80.2-1
- Rebase to upstream version 1.80.2

* Sat Jan 03 2026 James Wilson <packages@thesystem.dev> - 1.80.1-1
- Initial RPM package
