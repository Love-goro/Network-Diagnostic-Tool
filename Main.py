import streamlit as st
import subprocess
import platform
import re

st.title("🌐 Network Diagnostic Tool")
st.write("Simple troubleshooting tool for network connectivity issues")

# Input
target = st.text_input("Enter domain or IP address:", placeholder="example.com or 8.8.8.8")

if target:
    col1, col2, col3 = st.columns(3)

    # === PING TEST ===
    with col1:
        st.subheader("📡 Ping Test")
        if st.button("Run Ping"):
            with st.spinner("Pinging..."):
                try:
                    # Windows uses -n, Linux/Mac uses -c
                    param = '-n' if platform.system().lower() == 'windows' else '-c'
                    result = subprocess.run(
                        ['ping', param, '4', target],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )

                    if result.returncode == 0:
                        # Extract average time
                        output = result.stdout
                        if 'Average' in output or 'avg' in output:
                            # Try to find latency
                            match = re.search(r'Average = (\d+)ms', output) or \
                                    re.search(r'avg.*?= (\d+\.\d+)', output)
                            if match:
                                latency = float(match.group(1))
                                st.success(f"✅ Server reachable\n\n⏱️ Latency: {latency}ms")
                                if latency < 50:
                                    st.info("💡 Excellent connection")
                                elif latency < 150:
                                    st.info("💡 Good connection")
                                else:
                                    st.warning("💡 High latency detected")
                            else:
                                st.success("✅ Server is reachable")
                        else:
                            st.success("✅ Server is reachable")
                    else:
                        st.error("❌ Ping failed\n\n💡 Server may be down, blocking ICMP, or unreachable")

                except subprocess.TimeoutExpired:
                    st.error("❌ Request timed out")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    # === DNS LOOKUP ===
    with col2:
        st.subheader("🔍 DNS Lookup")
        if st.button("Run DNS Lookup"):
            with st.spinner("Looking up DNS..."):
                try:
                    # Use nslookup (works on Windows, Linux, Mac)
                    result = subprocess.run(
                        ['nslookup', target],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )

                    output = result.stdout

                    # Extract IP addresses
                    ips = re.findall(r'\d+\.\d+\.\d+\.\d+', output)
                    # Remove DNS server IPs (usually first two)
                    if len(ips) > 2:
                        ips = ips[2:]

                    if ips:
                        st.success("✅ DNS resolved successfully")
                        st.code('\n'.join([f"IP: {ip}" for ip in ips]))
                    else:
                        st.error("❌ DNS resolution failed\n\n💡 Domain might not exist or DNS issue")

                except subprocess.TimeoutExpired:
                    st.error("❌ DNS lookup timed out")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    # === TRACEROUTE ===
    with col3:
        st.subheader("🗺️ Traceroute")
        if st.button("Run Traceroute"):
            with st.spinner("Tracing route... (may take 30s)"):
                try:
                    # Windows uses tracert, Linux/Mac uses traceroute
                    cmd = 'tracert' if platform.system().lower() == 'windows' else 'traceroute'
                    result = subprocess.run(
                        [cmd, '-m', '15', target] if cmd == 'traceroute' else [cmd, '-h', '15', target],
                        capture_output=True,
                        text=True,
                        timeout=45
                    )

                    output = result.stdout

                    # Show first 10 hops only (keep it simple)
                    lines = output.split('\n')
                    hops = [line for line in lines if line.strip() and ('ms' in line.lower() or '*' in line)][:10]

                    if hops:
                        st.success(f"✅ Route traced ({len(hops)} hops)")
                        st.text('\n'.join(hops))
                        st.info("💡 Each hop is a router between you and the destination")
                    else:
                        st.warning("⚠️ Traceroute completed but no clear path found")

                except subprocess.TimeoutExpired:
                    st.warning("⚠️ Traceroute timed out\n\n💡 Some routers don't respond to traceroute")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Help section
with st.expander("ℹ️ How to use this tool"):
    st.markdown("""
    **Ping Test**: Checks if server is reachable and measures response time
    - ✅ Success = Server is online and responding
    - ❌ Failure = Server down, blocking pings, or network issue

    **DNS Lookup**: Translates domain name to IP address
    - ✅ Success = Domain is configured correctly
    - ❌ Failure = Domain doesn't exist or DNS misconfiguration

    **Traceroute**: Shows network path from you to the server
    - Useful for finding where slowdowns or failures occur
    - Each line is a "hop" (router) in the path
    """)

st.markdown("---")
st.caption("Simple diagnostic tool for first-line network troubleshooting")
