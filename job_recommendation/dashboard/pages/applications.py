import streamlit as st
import pandas as pd
from datetime import datetime
from tracking.database import ApplicationTracker
from tracking.models import ApplicationStatus
from credentials.vault import CredentialVault


def render_dashboard():
    """Render the application tracking dashboard."""
    
    st.title("📊 Application Dashboard")
    
    tracker = ApplicationTracker()
    stats = tracker.get_stats()
    
    # Stats cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total", stats["total"])
    with col2:
        st.metric("✅ Submitted", stats["submitted"])
    with col3:
        st.metric("❌ Failed", stats["failed"])
    with col4:
        st.metric("⏳ Queued", stats["queued"] + stats["in_progress"])
    
    st.markdown("---")
    
    # Filter options
    col1, col2 = st.columns([1, 3])
    with col1:
        status_filter = st.selectbox(
            "Filter by Status",
            ["All", "Submitted", "Failed", "Queued", "In Progress"]
        )
    
    # Get applications based on filter
    if status_filter == "All":
        applications = tracker.get_all_applications()
    else:
        status_map = {
            "Submitted": ApplicationStatus.SUBMITTED,
            "Failed": ApplicationStatus.FAILED,
            "Queued": ApplicationStatus.QUEUED,
            "In Progress": ApplicationStatus.IN_PROGRESS
        }
        applications = tracker.get_all_applications(status_map.get(status_filter))
    
    if not applications:
        st.info("No applications found. Start applying to jobs to see them here!")
        return
    
    # Convert to dataframe for display
    data = []
    for app in applications:
        status_emoji = {
            ApplicationStatus.SUBMITTED: "✅",
            ApplicationStatus.FAILED: "❌",
            ApplicationStatus.QUEUED: "⏳",
            ApplicationStatus.IN_PROGRESS: "🔄",
            ApplicationStatus.SKIPPED: "⏭️"
        }
        
        data.append({
            "Status": f"{status_emoji.get(app.status, '❓')} {app.status.value.title()}",
            "Company": app.company,
            "Role": app.job_title,
            "Portal": app.portal_type.title(),
            "Location": app.location or "N/A",
            "Applied": app.applied_at.strftime("%b %d, %Y") if app.applied_at else "Pending",
            "URL": app.job_url,
            "Error": app.error_message or ""
        })
    
    df = pd.DataFrame(data)
    
    # Display as table
    st.dataframe(
        df,
        column_config={
            "URL": st.column_config.LinkColumn("Job Link", display_text="View"),
            "Error": st.column_config.TextColumn("Error", width="medium")
        },
        hide_index=True,
        use_container_width=True
    )
    
    # Failed applications section
    failed_apps = [app for app in applications if app.status == ApplicationStatus.FAILED]
    if failed_apps:
        with st.expander(f"❌ Failed Applications ({len(failed_apps)})", expanded=False):
            for app in failed_apps:
                st.markdown(f"**{app.job_title}** at {app.company}")
                st.markdown(f"Error: `{app.error_message}`")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button(f"Retry", key=f"retry_{app.job_url}"):
                        tracker.update_status(app.job_url, ApplicationStatus.QUEUED)
                        st.rerun()
                with col2:
                    if st.button(f"Delete", key=f"delete_{app.job_url}"):
                        tracker.delete_application(app.job_url)
                        st.rerun()
                st.markdown("---")


def render_settings():
    """Render the credentials settings page."""
    
    st.title("⚙️ Settings")
    
    vault = CredentialVault()
    
    st.markdown("### 🔐 Portal Credentials")
    st.markdown("Store your login credentials for job portals. Credentials are encrypted locally.")
    
    # LinkedIn credentials
    st.markdown("#### LinkedIn")
    existing_linkedin = vault.get_credential("linkedin")
    
    with st.form("linkedin_creds"):
        linkedin_email = st.text_input(
            "Email",
            value=existing_linkedin.get("email", "") if existing_linkedin else ""
        )
        linkedin_password = st.text_input(
            "Password",
            type="password",
            value=""
        )
        linkedin_submit = st.form_submit_button("Save LinkedIn Credentials")
        
        if linkedin_submit:
            if linkedin_email and linkedin_password:
                vault.store_credential("linkedin", linkedin_email, linkedin_password)
                st.success("LinkedIn credentials saved!")
            else:
                st.error("Please fill in both email and password")
    
    if existing_linkedin:
        st.success(f"✅ LinkedIn credentials stored for: {existing_linkedin.get('email')}")
        if st.button("Delete LinkedIn Credentials"):
            vault.delete_credential("linkedin")
            st.rerun()
    
    st.markdown("---")
    
    # Show all stored platforms
    st.markdown("### Stored Credentials")
    platforms = vault.list_platforms()
    if platforms:
        for platform in platforms:
            cred = vault.get_credential(platform)
            st.markdown(f"- **{platform.title()}**: {cred.get('email', 'N/A')}")
    else:
        st.info("No credentials stored yet.")


def render_application_queue():
    """Render the application queue management page."""
    
    st.title("🚀 Application Queue")
    
    tracker = ApplicationTracker()
    
    # Get queued applications
    queued = tracker.get_all_applications(ApplicationStatus.QUEUED)
    in_progress = tracker.get_all_applications(ApplicationStatus.IN_PROGRESS)
    
    st.markdown(f"**{len(queued)}** jobs in queue, **{len(in_progress)}** in progress")
    
    if not queued and not in_progress:
        st.info("No jobs in queue. Select jobs from recommendations to add them.")
        return
    
    # Display queue
    for app in in_progress + queued:
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            status_icon = "🔄" if app.status == ApplicationStatus.IN_PROGRESS else "⏳"
            st.markdown(f"{status_icon} **{app.job_title}** at {app.company}")
        with col2:
            st.markdown(f"`{app.portal_type}`")
        with col3:
            if st.button("Remove", key=f"remove_{app.job_url}"):
                tracker.delete_application(app.job_url)
                st.rerun()


if __name__ == "__main__":
    render_dashboard()
