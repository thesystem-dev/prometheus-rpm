%global debug_package %{nil}
%global _missing_build_ids_terminate_build 0

Name:           nginx_exporter
Version:        1.5.4
Release:        1%{?dist}
Summary:        Prometheus exporter for NGINX

License:        Apache-2.0
URL:            https://github.com/nginxinc/nginx-prometheus-exporter

%ifarch aarch64
%global go_arch arm64
%global go_sha 9a4ca1d0d56ba10eb755916c5fe80bbce26f47912b3f4dfeb5f12016ba792d7c
%else
%global go_arch amd64
%global go_sha 93a8b31804cc0c4984d261bfd763765f11bf1651a5c03d3e9b0328228dd4430c
%endif

Source0: https://github.com/nginxinc/nginx-prometheus-exporter/releases/download/v%{version}/nginx-prometheus-exporter_%{version}_linux_%{go_arch}.tar.gz#/%{go_sha}
Source1: nginx_exporter.service

BuildRequires:  systemd-rpm-macros

ExclusiveArch: x86_64 aarch64

%{?systemd_requires}
%{?sysusers_requires_compat}

%description
Prometheus exporter for NGINX metrics.

%prep
%setup -q -c -T
tar -xf %{SOURCE0}

%build
/bin/true

%install
install -D -m 0755 nginx-prometheus-exporter %{buildroot}%{_bindir}/nginx_exporter

install -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/nginx_exporter.service

install -d %{buildroot}%{_sysusersdir}
cat > %{buildroot}%{_sysusersdir}/nginx_exporter.conf << 'EOF'
u nginx_exporter - "Prometheus NGINX exporter"
EOF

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


%post
%systemd_post nginx_exporter.service

%preun
%systemd_preun nginx_exporter.service

%postun
%systemd_postun_with_restart nginx_exporter.service

%files
%{_bindir}/nginx_exporter
%{_unitdir}/nginx_exporter.service
%{_sysusersdir}/nginx_exporter.conf
%license %{_licensedir}/%{name}/LICENSE
%license %{_licensedir}/%{name}/NOTICE

%changelog
* Sat Dec 05 2026 James Wilson <packages@thesystem.dev> - 1.5.4-1
- Rebase to upstream version 1.5.4

* Sat Aug 15 2026 James Wilson <packages@thesystem.dev> - 1.5.3-1
- Rebase to upstream version 1.5.3

* Wed Dec 17 2025 James Wilson <packages@thesystem.dev> - 1.5.1-1
- Initial RPM package
