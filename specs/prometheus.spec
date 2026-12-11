%global debug_package %{nil}
%global _missing_build_ids_terminate_build 0

Name:           prometheus
Version:        3.17.0
Release:        1%{?dist}
Summary:        Prometheus monitoring system and time series database

License:        Apache-2.0
URL:            https://prometheus.io/

%ifarch aarch64
%global prom_arch arm64
%global prom_sha 149efa3659ecb9b656f49ed1c3f6527e5d069730a0f7f54e072afa8f2377ae04
%else
%global prom_arch amd64
%global prom_sha 9a73a05033c76ccec9dba2285eabdd897d347186908fa79417356f915fdb9427
%endif

Source0: https://github.com/prometheus/prometheus/releases/download/v%{version}/prometheus-%{version}.linux-%{prom_arch}.tar.gz#/%{prom_sha}
Source1: prometheus.service
Source2: prometheus.tmpfiles.conf
Source3: prometheus.sysusers

BuildRequires:  systemd-rpm-macros

ExclusiveArch: x86_64 aarch64

%{?systemd_requires}
Conflicts:      prometheus-lts
%if 0%{?rhel} == 8
Requires(pre):  shadow-utils
%else
%{?sysusers_requires_compat}
%endif

%description
Prometheus is a systems and service monitoring system. It collects metrics
from configured targets at given intervals, evaluates rule expressions,
displays the results, and can trigger alerts if some condition is observed
to be true.

%prep
%setup -q -c -T
tar -xf %{SOURCE0}

%build
/bin/true

%install
cd prometheus-%{version}.linux-%{prom_arch}

install -D -m 0755 prometheus %{buildroot}%{_bindir}/prometheus
install -D -m 0755 promtool   %{buildroot}%{_bindir}/promtool

# Configuration (ship upstream example config)
install -D -m 0644 prometheus.yml %{buildroot}%{_sysconfdir}/prometheus/prometheus.yml

# Runtime data directory
install -d -m 0750 %{buildroot}/var/lib/prometheus

# systemd unit
install -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/prometheus.service
install -D -m 0644 %{SOURCE2} %{buildroot}%{_tmpfilesdir}/prometheus.conf

# sysusers (EL8+)
install -D -m 0644 %{SOURCE3} %{buildroot}%{_sysusersdir}/prometheus.conf

# License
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


%pre
%if 0%{?rhel} == 8
getent group prometheus >/dev/null 2>&1 || groupadd -r prometheus >/dev/null 2>&1 || :
getent passwd prometheus >/dev/null 2>&1 || useradd -r -g prometheus -d /var/lib/prometheus -s /sbin/nologin -c "Prometheus monitoring system" prometheus >/dev/null 2>&1 || :
%else
%sysusers_create_compat %{SOURCE3}
%endif

%post
%systemd_post prometheus.service
if [ $1 -eq 1 ] && [ -x /usr/bin/systemd-tmpfiles ]; then
  /usr/bin/systemd-tmpfiles --create %{_tmpfilesdir}/prometheus.conf >/dev/null 2>&1 || :
fi

%preun
%systemd_preun prometheus.service

%postun
%systemd_postun_with_restart prometheus.service

%files
%{_bindir}/prometheus
%{_bindir}/promtool
%config(noreplace) %{_sysconfdir}/prometheus/prometheus.yml
%{_unitdir}/prometheus.service
%{_tmpfilesdir}/prometheus.conf
%{_sysusersdir}/prometheus.conf
%attr(0750,prometheus,prometheus) %dir /var/lib/prometheus
%license %{_licensedir}/%{name}/LICENSE
%license %{_licensedir}/%{name}/NOTICE

%changelog
* Fri Dec 11 2026 James Wilson <packages@thesystem.dev> - 3.17.0-1
- Rebase to upstream version 3.17.0

* Thu Nov 05 2026 James Wilson <packages@thesystem.dev> - 3.16.0-1
- Rebase to upstream version 3.16.0

* Thu Oct 22 2026 James Wilson <packages@thesystem.dev> - 3.15.1-1
- Rebase to upstream version 3.15.1

* Wed Sep 30 2026 James Wilson <packages@thesystem.dev> - 3.15.0-1
- Rebase to upstream version 3.15.0

* Wed Aug 19 2026 James Wilson <packages@thesystem.dev> - 3.14.0-1
- Rebase to upstream version 3.14.0

* Mon Aug 03 2026 James Wilson <packages@thesystem.dev> - 3.13.2-1
- Rebase to upstream version 3.13.2

* Wed Jul 15 2026 James Wilson <packages@thesystem.dev> - 3.13.1-1
- Rebase to upstream version 3.13.1

* Sun Jul 05 2026 James Wilson <packages@thesystem.dev> - 3.13.0-1
- Rebase to upstream version 3.13.0

* Mon Jun 01 2026 James Wilson <packages@thesystem.dev> - 3.12.0-1
- Rebase to upstream version 3.12.0

* Tue Apr 28 2026 James Wilson <packages@thesystem.dev> - 3.11.3-1
- Rebase to upstream version 3.11.3

* Thu Apr 16 2026 James Wilson <packages@thesystem.dev> - 3.11.2-1
- Rebase to upstream version 3.11.2

* Thu Apr 09 2026 James Wilson <packages@thesystem.dev> - 3.11.1-1
- Rebase to upstream version 3.11.1

* Sun Mar 01 2026 James Wilson <packages@thesystem.dev> - 3.10.0-1
- Rebase to upstream version 3.10.0

* Thu Feb 26 2026 James Wilson <packages@thesystem.dev> - 3.9.1-4
- Add ExecReload with SIGHUP support to prometheus.service

* Thu Feb 12 2026 James Wilson <packages@thesystem.dev> - 3.9.1-3
- Fix EL8 PREIN regression; create prometheus account in %pre on EL8 and use sysusers compat on EL9-EL10

* Wed Feb 11 2026 James Wilson <packages@thesystem.dev> - 3.9.1-2
- Create prometheus account in %pre via sysusers for correct file ownership on install

* Tue Jan 13 2026 James Wilson <packages@thesystem.dev> - 3.9.1-1
- Rebase to upstream version 3.9.1

* Wed Dec 17 2025 James Wilson <packages@thesystem.dev> - 3.8.1-1
- Initial RPM package
