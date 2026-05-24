import streamlit as st
import pandas as pd
import numpy as np

# Set up webpage layout
st.set_page_config(page_title="Advanced EMI Calculator", page_icon="💰", layout="wide")
st.title("💰 Advanced EMI Calculator & Loan Tracker (with Full GST Breakdown)")
st.write("Track your monthly loan schedule, calculate implicit interest, processing fees, and optional GST on EMI interest.")

# Two distinct tabs
tab1, tab2 = st.tabs(["1️⃣ EMI & Monthly Tracker", "2️⃣ Calculate Interest from EMI"])

# ----------------- TAB 1: STANDARD EMI CALCULATOR WITH FULL GST -----------------
with tab1:
    col_in, col_out = st.columns([1, 2]) # Split screen into input and output
    
    with col_in:
        st.subheader("Loan Inputs")
        loan_amount = st.number_input("Loan Amount ($ / ₹)", min_value=0.0, value=215000.0, step=5000.0)
        annual_rate = st.number_input("Annual Interest Rate (%)", min_value=0.1, max_value=50.0, value=12.99, step=0.01)
        months = st.number_input("Loan Tenure (Total Months)", min_value=1, max_value=360, value=24, step=1)
        
        st.markdown("---")
        st.subheader("⚙️ Fees & GST Configuration")
        processing_fee_percent = st.number_input("Processing Fees (%)", min_value=0.0, max_value=10.0, value=3.1, step=0.1)
        pf_gst_percent = st.number_input("GST on Processing Fees (%)", min_value=0.0, max_value=28.0, value=18.0, step=1.0)
        
        # UPGRADE: Added Optional GST on Monthly EMI Interest
        st.markdown(" ")
        emi_gst_percent = st.number_input("Optional: GST on EMI Interest (%) (e.g., 18% for Credit Card/No-Cost EMIs)", min_value=0.0, max_value=28.0, value=0.0, step=1.0)
        
        st.markdown("---")
        st.subheader("💡 Optional Prepayment")
        extra_payment = st.number_input("Extra Payment Amount ($ / ₹)", min_value=0.0, value=0.0, step=5000.0)
        extra_month = st.number_input("In which month do you want to pay extra? (Month Number)", min_value=1, max_value=int(months), value=12)

    with col_out:
        st.subheader("Calculation Report")
        
        monthly_rate = (annual_rate / 12) / 100
        
        # Core EMI Formula
        if monthly_rate > 0:
            emi = loan_amount * monthly_rate * ((1 + monthly_rate) ** months) / (((1 + monthly_rate) ** months) - 1)
        else:
            emi = loan_amount / months
            
        processing_fee_amount = loan_amount * (processing_fee_percent / 100)
        pf_gst_amount = processing_fee_amount * (pf_gst_percent / 100)
        
        st.success(f"### Base Monthly EMI: ₹ {round(emi, 2):,}")
        
        col_fee1, col_fee2 = st.columns(2)
        col_fee1.info(f"Processing Fees (Basic): ₹ {round(processing_fee_amount, 2):,}")
        col_fee2.warning(f"GST on Processing Fees ({pf_gst_percent}%): ₹ {round(pf_gst_amount, 2):,}")
        
        # --- Generating Monthly Amortization Schedule with EMI GST ---
        remaining_balance = loan_amount
        schedule_data = []
        total_interest_paid = 0
        total_emi_gst_paid = 0
        actual_months_taken = 0
        
        for i in range(1, int(months) + 1):
            if remaining_balance <= 0:
                break
                
            actual_months_taken += 1
            interest_for_month = remaining_balance * monthly_rate
            principal_for_month = emi - interest_for_month
            
            if remaining_balance < principal_for_month:
                principal_for_month = remaining_balance
                
            remaining_balance -= principal_for_month
            total_interest_paid += interest_for_month
            
            # Calculating GST on the interest component for this specific month
            interest_gst_this_month = interest_for_month * (emi_gst_percent / 100)
            total_emi_gst_paid += interest_gst_this_month
            
            applied_extra = 0
            if i == extra_month and extra_payment > 0:
                if remaining_balance > extra_payment:
                    applied_extra = extra_payment
                    remaining_balance -= applied_extra
                else:
                    applied_extra = remaining_balance
                    remaining_balance = 0
            
            schedule_data.append({
                "Month": i,
                "Base EMI Paid": round(emi, 2),
                "Interest Component": round(interest_for_month, 2),
                "Principal Component": round(principal_for_month, 2),
                "GST on Interest": round(interest_gst_this_month, 2), # Track GST monthly
                "Total Monthly Outflow": round(emi + interest_gst_this_month, 2), # Base EMI + GST
                "Extra Paid": round(applied_extra, 2),
                "Remaining Loan Balance": round(max(0, remaining_balance), 2)
            })
            
        df = pd.DataFrame(schedule_data)
        
        # Display Summary Metrics including both GST components
        st.markdown("### 📊 Loan Impact Summary (Including Fees & All GST):")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Interest Paid", f"₹ {round(total_interest_paid, 2):,}")
        
        # Combined GST
        grand_total_gst = pf_gst_amount + total_emi_gst_paid
        c2.metric("Total GST Cost", f"₹ {round(grand_total_gst, 2):,}", help=f"Processing Fee GST: ₹{round(pf_gst_amount, 2)} + EMI Interest GST: ₹{round(total_emi_gst_paid, 2)}")
        
        # Grand Total Cost = Principal + Interest + Fees + Both GSTs
        total_net_payable = loan_amount + total_interest_paid + processing_fee_amount + grand_total_gst
        c3.metric("Total Cost of Loan", f"₹ {round(total_net_payable, 2):,}")
        c4.metric("Actual Tenure Taken", f"{actual_months_taken} Months")
        
        if extra_payment > 0 and remaining_balance == 0:
            saved_months = months - actual_months_taken
            if saved_months > 0:
                st.balloons() 
                st.warning(f"🎉 Great job! Your extra payment saved you {int(saved_months)} months of loan tenure!")

        # Display Schedule Table
        st.markdown("### 📅 Monthly Amortization Schedule")
        st.dataframe(df, use_container_width=True, hide_index=True)


# ----------------- TAB 2: REVERSE CALCULATOR WITH FULL GST -----------------
with tab2:
    col2_in, col2_out = st.columns([1, 2])
    
    with col2_in:
        st.subheader("Known Details")
        loan_amount_2 = st.number_input("Loan Amount ($ / ₹)", min_value=0.0, value=215000.0, step=5000.0, key="l2")
        emi_2 = st.number_input("Your Fixed Monthly EMI ($ / ₹)", min_value=0.0, value=10220.48, step=100.0)
        months_2 = st.number_input("Loan Tenure (Total Months)", min_value=1, max_value=360, value=24, step=1, key="m2")
        
        st.markdown("---")
        st.subheader("⚙️ Fees & GST Configuration")
        processing_fee_percent_2 = st.number_input("Processing Fees (%)", min_value=0.0, max_value=10.0, value=3.1, step=0.1, key="pf2")
        pf_gst_percent_2 = st.number_input("GST on Processing Fees (%)", min_value=0.0, max_value=28.0, value=18.0, step=1.0, key="gst2")
        emi_gst_percent_2 = st.number_input("Optional: GST on EMI Interest (%)", min_value=0.0, max_value=28.0, value=0.0, step=1.0, key="emigst2")
        
        st.markdown("---")
        st.subheader("💡 Optional Prepayment for Tab 2")
        extra_payment_2 = st.number_input("Extra Payment Amount ($ / ₹)", min_value=0.0, value=0.0, step=5000.0, key="ex2")
        extra_month_2 = st.number_input("In which month do you want to pay extra? (Month Number)", min_value=1, max_value=int(months_2), value=12, key="exm2")

    with col2_out:
        st.subheader("Reverse Calculation Report")
        
        if (emi_2 * months_2) <= loan_amount_2:
            st.error("⚠️ Error: Your Monthly EMI is too low to pay off this Loan Amount within the given tenure. Please enter a valid EMI.")
        else:
            rate_guess = (emi_2 * months_2 - loan_amount_2) / (loan_amount_2 * months_2)
            
            for _ in range(100):
                f = loan_amount_2 * rate_guess * ((1 + rate_guess) ** months_2) / (((1 + rate_guess) ** months_2) - 1) - emi_2
                df_dt = loan_amount_2 * ((1 + rate_guess) ** months_2) * (((1 + rate_guess) ** months_2) - 1 - months_2 * rate_guess) / (((1 + rate_guess) ** months_2) - 1) ** 2
                if abs(f) < 1e-5:
                    break
                rate_guess = rate_guess - f / df_dt if df_dt != 0 else rate_guess

            monthly_rate_2 = rate_guess
            calculated_annual_rate = monthly_rate_2 * 12 * 100
            
            processing_fee_amount_2 = loan_amount_2 * (processing_fee_percent_2 / 100)
            pf_gst_amount_2 = processing_fee_amount_2 * (pf_gst_percent_2 / 100)
            
            st.success(f"### Implied Annual Interest Rate detected: {round(calculated_annual_rate, 2)}%")
            
            col2_fee1, col2_fee2 = st.columns(2)
            col2_fee1.info(f"Processing Fees (Basic): ₹ {round(processing_fee_amount_2, 2):,}")
            col2_fee2.warning(f"GST on Processing Fees ({pf_gst_percent_2}%): ₹ {round(pf_gst_amount_2, 2):,}")
            
            # --- Generating Schedule History for Tab 2 ---
            remaining_balance_2 = loan_amount_2
            schedule_data_2 = []
            total_interest_paid_2 = 0
            total_emi_gst_paid_2 = 0
            actual_months_taken_2 = 0
            
            for i in range(1, int(months_2) + 1):
                if remaining_balance_2 <= 0:
                    break
                    
                actual_months_taken_2 += 1
                interest_for_month_2 = remaining_balance_2 * monthly_rate_2
                principal_for_month_2 = emi_2 - interest_for_month_2
                
                if remaining_balance_2 < principal_for_month_2:
                    principal_for_month_2 = remaining_balance_2
                    
                remaining_balance_2 -= principal_for_month_2
                total_interest_paid_2 += interest_for_month_2
                
                # Monthly Interest GST for Tab 2
                interest_gst_this_month_2 = interest_for_month_2 * (emi_gst_percent_2 / 100)
                total_emi_gst_paid_2 += interest_gst_this_month_2
                
                applied_extra_2 = 0
                if i == extra_month_2 and extra_payment_2 > 0:
                    if remaining_balance_2 > extra_payment_2:
                        applied_extra_2 = extra_payment_2
                        remaining_balance_2 -= applied_extra_2
                    else:
                        applied_extra_2 = remaining_balance_2
                        remaining_balance_2 = 0
                
                schedule_data_2.append({
                    "Month": i,
                    "Base EMI Paid": round(emi_2, 2),
                    "Interest Component": round(interest_for_month_2, 2),
                    "Principal Component": round(principal_for_month_2, 2),
                    "GST on Interest": round(interest_gst_this_month_2, 2),
                    "Total Monthly Outflow": round(emi_2 + interest_gst_this_month_2, 2),
                    "Extra Paid": round(applied_extra_2, 2),
                    "Remaining Loan Balance": round(max(0, remaining_balance_2), 2)
                })
                
            df_2 = pd.DataFrame(schedule_data_2)
            
            # Display Summary Metrics for Tab 2 including all GST
            st.markdown("### 📊 Loan Impact Summary (Including Fees & All GST):")
            cc1, cc2, cc3, cc4 = st.columns(4)
            cc1.metric("Total Implicit Interest Cost", f"₹ {round(total_interest_paid_2, 2):,}")
            
            grand_total_gst_2 = pf_gst_amount_2 + total_emi_gst_paid_2
            cc2.metric("Total GST Cost", f"₹ {round(grand_total_gst_2, 2):,}", help=f"Processing Fee GST: ₹{round(pf_gst_amount_2, 2)} + EMI Interest GST: ₹{round(total_emi_gst_paid_2, 2)}")
            
            total_net_payable_2 = loan_amount_2 + total_interest_paid_2 + processing_fee_amount_2 + grand_total_gst_2
            cc3.metric("Total Cost of Loan", f"₹ {round(total_net_payable_2, 2):,}")
            cc4.metric("Actual Tenure Taken", f"{actual_months_taken_2} Months")
            
            if extra_payment_2 > 0 and remaining_balance_2 == 0:
                saved_months_2 = months_2 - actual_months_taken_2
                if saved_months_2 > 0:
                    st.balloons()
                    st.warning(f"🎉 Awesome! This extra payment clears your loan {int(saved_months_2)} months early!")

            # Display Schedule Table for Tab 2
            st.markdown("### 📅 Monthly Amortization Schedule (History)")
            st.dataframe(df_2, use_container_width=True, hide_index=True)